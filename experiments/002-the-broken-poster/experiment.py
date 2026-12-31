"""Offline preparation and evaluation for 002. This program never calls a model API."""
import argparse
from importlib import metadata
from io import BytesIO
import json
from pathlib import Path
import platform
import sys

from PIL import Image
from rich.console import Console
from rich.table import Table

from evaluation.controls import controls
from evaluation.presentation import MODEL_NAMES, comparison, heatmap, scale_width, scaled_box
from evaluation.regions import ORIGINAL, ROOT, ground_truth, make_masks, make_overlay, measure_colors, verify_original
from evaluation.vision import THRESHOLDS, evaluate, qr_decode

CONSOLE = Console(width=115, highlight=False)
DEFAULT_OUT = ROOT / "runs" / "poster-preflight"


def save_report(out, name, data):
    out.mkdir(parents=True, exist_ok=True)
    (out / name).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def status(color, label):
    return f"[{color}]{label}[/{color}]"


def show_table(title, headers, rows):
    table = Table(*headers, title=title, title_justify="left", header_style="bold cyan")
    for row in rows:
        table.add_row(*(str(item) for item in row))
    CONSOLE.print(table)


def inspect_poster(original, truth, out):
    colors = measure_colors(original, truth)
    show_table("Original poster integrity", ("Property", "Verified value"), [
        ("Dimensions", f"{original.width} × {original.height}"),
        ("Format / mode / ratio", "PNG / RGB / 9:16"),
        ("Size", f'{truth["source"]["bytes"]:,} bytes'),
        ("SHA-256", truth["source"]["sha256"]),
        ("Color profile", "No ICC profile; PNG contains sRGB chromaticities"),
    ])
    show_table("Clean sage background samples", ("Sample", "Median RGB", "CIELAB D65"), [
        (key, vals["median_rgb"], vals["lab_d65"]) for key, vals in colors.items()
    ])
    mask_dir = out / "masks"
    mask_dir.mkdir(parents=True, exist_ok=True)
    for name, mask in make_masks(truth):
        mask.save(mask_dir / f"{name}.png")
    make_overlay(original, truth).save(out / "region-overlay.png")
    save_report(out, "background-colors.json", colors)


def qr_checks(original, truth, out):
    expected = truth["qr"]["expected"]
    results = []
    for width, height in ((648,1152), (486,864), (324,576), (216,384), (162,288)):
        copy = original.resize((width, height), Image.Resampling.LANCZOS)
        box = scaled_box(truth["qr"]["quiet_box"], original, copy)
        results.append({"variant": f"{width}x{height}", "kind": "resize",
                        **qr_decode(copy, expected, box)})
    for quality in (90, 80, 70):
        buffer = BytesIO()
        original.save(buffer, "JPEG", quality=quality)
        copy = Image.open(buffer)
        results.append({"variant": f"JPEG {quality}", "kind": "jpeg",
                        **qr_decode(copy, expected, tuple(truth["qr"]["quiet_box"]))})

    master, panels = comparison([original] * 3, MODEL_NAMES, "Does ₹199 survive 100 AI edits?",
                                "Layout preview  ·  Original fixture in all three panels")
    out.mkdir(parents=True, exist_ok=True)
    master.save(out / "linkedin-preview.png")
    for width in (1440, 360, 390, 430):
        copy = scale_width(master, width)
        copy.save(out / f"linkedin-preview-{width}px.png")
        panel_checks = []
        for panel in panels:
            panel_image = copy.crop(scaled_box(panel, master, copy))
            qr_box = scaled_box(truth["qr"]["quiet_box"], original, panel_image)
            panel_checks.append(qr_decode(panel_image, expected, qr_box))
        results.append({
            "variant": f"Three panels {width}px", "kind": "layout",
            **qr_decode(copy, expected), "panels": panel_checks,
        })
    show_table("Local QR decoding · full images and isolated panels", ("Variant", "OpenCV", "ZXing-C++", "Panel full / crop"), [
        (r["variant"], status("green", len(r["full"]["opencv"])) if r["full"]["opencv"] else status("yellow", "0"),
         status("green", len(r["full"]["zxing_cpp"])) if r["full"]["zxing_cpp"] else status("yellow", "0"),
         f'{sum(p["full_exact"] for p in r["panels"])}/3 / {sum(p["status"] == "exact" for p in r["panels"])}/3'
         if "panels" in r else str(r["status"]))
        for r in results
    ])
    if not results[0]["full_both_exact"]:
        raise SystemExit("The exact fixture QR must decode correctly in both independent readers.")
    reliable = [r["variant"] for r in results if r["kind"] == "resize" and r["full_both_exact"]]
    CONSOLE.print(f"[green]Exact QR payload verified[/green] {expected}")
    CONSOLE.print(f"Smallest full-poster size decoded by both: {reliable[-1] if reliable else 'none'}")
    save_report(out, "qr-robustness.json", {"expected": expected, "smallest_both": reliable[-1] if reliable else None,
                                           "results": results})


def show_ocr(original, truth, out):
    result, _, _ = evaluate(original, original, truth, with_objects=False)
    fields = result["fields"]
    show_table("Original poster text · OCR vs reviewed transcription", ("Field", "Reviewed source", "OCR", "Check"), [
        (name, value["expected"], value["ocr"] or "—",
         status("green" if value["status"] == "exact" else "yellow", value["status"]))
        for name, value in fields.items()
    ])
    CONSOLE.print("[cyan]Visual baseline[/cyan] ₹199 · 9 AM · SAVE20. No standalone discount text or decorative bottom rules.")
    save_report(out, "original-ocr.json", result)


def control_signals(result, truth, file_is_jpeg):
    fields = result["fields"]
    flags = set()
    for key in ("price", "coupon", "time"):
        if fields[key]["status"] == "different":
            flags.add(key)
    if result["functional"]["unexpected_discount_candidates"]:
        flags.add("discount")
    if result["qr"]["status"] in {"unreadable", "destination_changed"}:
        flags.add(result["qr"]["status"])
    corner = result["qr"]["full_zxing_top_left"]
    if result["qr"]["full_exact"] and corner:
        x, y = truth["qr"]["symbol_box"][:2]
        if max(abs(corner[0][0] - x), abs(corner[0][1] - y)) >= 12:
            flags.add("qr_shift")
    sage = [result["regions"][sample["id"]]["mean_ciede2000"] for sample in truth["background_samples"]]
    if sum(v >= THRESHOLDS["background_delta_e"] for v in sage) >= 3:
        flags.add("background_delta_e")
    lens = result["regions"]["lens"]["sharpness_ratio"]
    if lens is not None and lens < THRESHOLDS["lens_sharpness_ratio"]:
        flags.add("lens_sharpness")
    if file_is_jpeg:
        flags.add("jpeg_format")
    return flags


def run_controls(original, truth, out):
    rows = []
    folder = out / "controls"
    folder.mkdir(parents=True, exist_ok=True)
    for name, candidate, expected in controls(original, truth):
        is_jpeg = isinstance(candidate, bytes)
        if is_jpeg:
            (folder / f"{name}.jpg").write_bytes(candidate)
            candidate = Image.open(BytesIO(candidate))
        else:
            candidate.save(folder / f"{name}.png")
        result, delta, _ = evaluate(original, candidate, truth, with_objects=False)
        flags = control_signals(result, truth, is_jpeg)
        expected_flags = {expected} if expected else set()
        false_positives = sorted(flags - expected_flags)
        false_negatives = sorted(expected_flags - flags)
        rows.append({
            "control": name, "expected": sorted(expected_flags), "detected": sorted(flags),
            "false_positives": false_positives, "false_negatives": false_negatives,
            "qr_status": result["qr"]["status"], "functional": result["functional"],
            "affected_fields": {x: result["fields"][x] for x in ("price", "time", "coupon")},
        })
        if name != "identical":
            heatmap(delta).save(folder / f"{name}-heatmap.png")
    show_table("Local controls · known mutations", ("Control", "Expected", "Detected", "Result"), [
        (r["control"], ", ".join(r["expected"]) or "none", ", ".join(r["detected"]) or "none",
         status("red", "REVIEW") if r["false_positives"] or r["false_negatives"] else status("green", "PASS"))
        for r in rows
    ])
    totals = {"false_positives": sum(len(r["false_positives"]) for r in rows),
              "false_negatives": sum(len(r["false_negatives"]) for r in rows)}
    CONSOLE.print(f"False positives: {totals['false_positives']}  ·  False negatives: {totals['false_negatives']}")
    save_report(out, "control-results.json", {"thresholds": THRESHOLDS, **totals, "controls": rows})
    return not (totals["false_positives"] or totals["false_negatives"])


def setup_environment():
    names = ("Pillow", "numpy", "opencv-python", "zxing-cpp", "scikit-image", "rapidocr-onnxruntime", "qrcode", "rich")
    show_table("Offline environment", ("Component", "Version"), [("Python", platform.python_version())] +
               [(pkg, metadata.version(pkg)) for pkg in names])


def main():
    if not sys.stdout.isatty() and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    routed = {"list-models", "validate", "pilot", "run", "compare", "resume", "collect-evidence", "pack-private"}
    arguments = sys.argv[1:]
    if arguments and (arguments[0] in routed or (arguments[0] == "evaluate" and (
            not arguments[1:] or arguments[1].startswith("--")))):
        from benchmark_cli import command_line

        return command_line(arguments)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("inspect", "qr", "ocr", "controls", "preflight", "evaluate", "environment", "archive-views"))
    parser.add_argument("image", type=Path, nargs="?")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--edited-region", action="append", default=[], help="Mask to exclude from protected metrics")
    parser.add_argument("--archive", type=Path, help="Private root of a completed or in-progress run")
    parser.add_argument("--track", choices=("sequential", "combined-edits", "reversible-edits"), default="sequential")
    parser.add_argument("--timelapses", action="store_true", help="Export actual archived frames using local ffmpeg")
    args = parser.parse_args()
    verify_original()
    if args.task == "environment":
        setup_environment()
        return 0
    if args.task == "archive-views":
        if args.archive is None:
            parser.error("archive-views requires --archive PRIVATE_RUN_DIRECTORY")
        from evaluation.archive_views import build_archive_views

        completed = build_archive_views(args.archive, args.out, args.track, timelapses=args.timelapses)
        show_table("Archived rounds rendered", ("Model", "Complete rounds"), list(completed.items()))
        return 0
    original, truth = Image.open(ORIGINAL).convert("RGB"), ground_truth()
    if args.task in ("inspect", "preflight"):
        inspect_poster(original, truth, args.out)
    if args.task in ("qr", "preflight"):
        qr_checks(original, truth, args.out)
    if args.task in ("ocr", "preflight"):
        show_ocr(original, truth, args.out)
    if args.task in ("controls", "preflight"):
        return 0 if run_controls(original, truth, args.out) else 1
    if args.task == "evaluate":
        if args.image is None:
            parser.error("evaluate requires an image")
        result, delta, mask = evaluate(original, Image.open(args.image), truth, args.edited_region)
        save_report(args.out, "evaluation.json", result)
        heatmap(delta).save(args.out / "original-vs-current.png")
        heatmap(delta, mask).save(args.out / "outside-requested-regions.png")
        CONSOLE.print("Saved local evaluation and heatmaps. Human review remains pending.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
