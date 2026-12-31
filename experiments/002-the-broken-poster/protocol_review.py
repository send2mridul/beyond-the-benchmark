"""Offline reproducibility tools for the versioned protocol."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from benchmark import document_hash, protocol_rows, registry
from evaluation.artifacts import read_json
from evaluation.presentation import font
from evaluation.regions import ORIGINAL, ROOT, ground_truth, load_masks, verify_original
from evaluation.vision import evaluate, normalize_image

VERSION = "v2"
FOLDER = ROOT / "protocols" / VERSION
TRACKS = ("sequential", "combined", "reversible")
MASK_ROUNDS = (37,38,41,42,45,48,52,53,55,59,60,62,64,65,66,69,80,81,82,84,85,89,94,99)


def candidate():
    return {track: protocol_rows(VERSION, track) for track in TRACKS}


def editable_mask(masks, names, fixed):
    allowed = np.zeros_like(fixed)
    for name in names:
        allowed |= masks[name]
    return allowed & ~fixed


def mask_pack():
    truth = ground_truth(VERSION)
    masks = load_masks(truth)
    fixed = np.zeros_like(masks["qr_quiet"])
    for field in truth["fields"]:
        fixed |= masks[field["id"]]
    fixed |= masks["arrow"] | masks["qr_quiet"]
    for sample in truth["background_samples"]:
        x, y, a, b = sample["box"]
        fixed[y:b, x:a] = True
    return masks, fixed


def verify_plans(plans):
    manifest = read_json(FOLDER / "manifest.json")
    if verify_original()["sha256"] != manifest["fixture_sha256"]:
        raise ValueError("Wrong fixture.")
    models = registry()
    if any(document_hash(models[key]) != manifest["provider_sha256"][key] for key in manifest["cohort"]):
        raise ValueError("A selected route differs from the pinned provider configuration.")
    masks, fixed = mask_pack()
    ledger = read_json(FOLDER / "state-ledger.json")
    events, history = {}, set()
    for event in ledger["events"]:
        key, n = event["target"], event["round"]
        if event["from_round"] != events.get(key, 0):
            raise ValueError("Broken state transition.")
        events[key] = n
        history.add((key, n))
    total = 0
    for track, rows in plans.items():
        if len(rows) != manifest["request_counts_per_model"][track] or len({r["prompt"] for r in rows}) != len(rows):
            raise ValueError(f"Wrong request counts or duplicate prompt in {track}.")
        for index, row in enumerate(rows, 1):
            parent = index - 1 if track == "sequential" or (track == "reversible" and index % 2 == 0) else 0
            if row["round"] != index or row["input_round"] != parent:
                raise ValueError(f"Unexpected predecessor in {track} {index}.")
            if not row["prompt"].endswith(manifest["common_preservation"]):
                raise ValueError(f"Preservation wording differs in {track} {index}.")
            mask = editable_mask(masks, row["allowed_edit_regions"], fixed)
            if not mask.any() or np.any(mask & fixed):
                raise ValueError(f"Invalid editable area in {track} {index}.")
            if track == "combined":
                active = ledger["milestones"][str(row["milestone"])]
                if row["target_checks"] != {key: state["expected"] for key, state in active.items()}:
                    raise ValueError("Combined milestone checklist drifted.")
                required = {m for state in active.values() if state["changes_original"] for m in state["masks"]}
                if set(row["allowed_edit_regions"]) != required:
                    raise ValueError("Combined footprint differs from its active target union.")
            if track == "sequential" and any((key, n) not in history or n >= index
                                            for key, n in row["prerequisites"].items()):
                raise ValueError("Unresolved prerequisite reference.")
        total += len(rows)
    if total * len(manifest["cohort"]) != manifest["total_requests"]:
        raise ValueError("Wrong cohort request count.")


def rendered(plans):
    lines = ["# Experiment 002 · Exact v2 prompts", "",
             "**Revised draft pending final approval.** Generated from the versioned JSON. Each text block is the exact complete API prompt.", "",
             "Input 0 is the canonical original. Other input numbers refer to the native archived output for the same model and track.", ""]
    for track, rows in plans.items():
        lines.extend((f"## {track.title()} · {len(rows)} requests per model", ""))
        for row in rows:
            suffix = f" · Milestone {row['milestone']}" if track == "combined" else ""
            if track == "reversible":
                suffix = f" · Pair {row['pair']} · {row['phase']}"
            lines.extend((f"### {track.title()} {row['round']:03}{suffix}", "",
                          f"Input round **{row['input_round']}**. Editable masks: " +
                          ", ".join(row["allowed_edit_regions"]) + ".", "",
                          "~~~text", row["prompt"], "~~~", "", "**Expected checks**", ""))
            lines.extend(f"- **{key}** · {value}" for key, value in row["target_checks"].items())
            if row["prerequisites"]:
                lines.extend(("", "**Prerequisites**", ""))
                lines.extend(f"- **{key}** from round {number:03}" for key, number in row["prerequisites"].items())
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def changes(plans):
    lines = ["# Experiment 002 · Prompt changelog", "",
             "Each changed API prompt is shown in full. Identical prompt text is listed separately. Mask and dependency changes are recorded even when the submitted text is identical.", ""]
    for track, rows in plans.items():
        previous = read_json(ROOT / "protocols" / "v1" / f"{track}.json")["rounds"]
        untouched = []
        lines.extend((f"## {track.title()}", ""))
        for old, new in zip(previous, rows, strict=True):
            n = new["round"]
            if old["prompt"] == new["prompt"]:
                untouched.append(f"{n:03}")
                continue
            lines.extend((f"### {track.title()} {n:03}", "", "Before", "", "~~~text", old["prompt"], "~~~", "",
                          "After", "", "~~~text", new["prompt"], "~~~", ""))
        lines.extend(("Unchanged prompt text: " + (", ".join(untouched) or "none") + ".", "", "| Round | v1 mask | v2 mask | Planned prerequisites |",
                      "|---|---|---|---|"))
        for old, new in zip(previous, rows, strict=True):
            before, after = old["allowed_edit_regions"], new["allowed_edit_regions"]
            needs = [f"{key}@{n:03}" for key, n in new["prerequisites"].items()]
            if before != after or needs:
                lines.append(f"| {new['round']:03} | {', '.join(before)} | {', '.join(after)} | {', '.join(needs) or '—'} |")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def overlay_scopes(plans, output):
    """Show the exact post-protection masks as cyan filled areas on the fixture."""
    masks, fixed = mask_pack()
    with Image.open(ORIGINAL) as original:
        original = original.convert("RGB")
    tint = Image.new("RGB", original.size, "#24f8c6")
    guard = Image.new("RGB", original.size, "#f49f45")
    background = Image.composite(Image.blend(original, guard, .32), original, Image.fromarray(fixed))
    sets = {
        "combined": [(f'Milestone {row["milestone"]:03}', row) for row in plans["combined"]],
        "sequential-a": [(f"Round {n:03}", plans["sequential"][n - 1]) for n in MASK_ROUNDS[:12]],
        "sequential-b": [(f"Round {n:03}", plans["sequential"][n - 1]) for n in MASK_ROUNDS[12:]],
    }
    output.mkdir(parents=True, exist_ok=True)
    stats = {}
    for key, entries in sets.items():
        combined = key == "combined"
        columns, tile = (5,255) if combined else (4,325)
        crop = (0, 0, 648, 1152) if combined else (0, 232, 648, 693)
        height = round((crop[3] - crop[1]) * tile / 648)
        row_height = height + 57
        page = Image.new("RGB", (columns*(tile+10)+38, 95+((len(entries)+columns-1)//columns)*row_height), "#14221e")
        draw = ImageDraw.Draw(page)
        draw.text((23, 15), f"Pixel Pier · {'Combined milestones' if combined else 'Sequential scoring masks'}", fill="#f6f5ec", font=font(27, True))
        draw.text((24, 53), "Mint: allowed edits    Amber: fixed text, QR and colour references", fill="#dce8dd", font=font(16))
        for i, (label, row) in enumerate(entries):
            x, y = 24 + (i%columns)*(tile+10), 89 + (i//columns)*row_height
            area = editable_mask(masks, row["allowed_edit_regions"], fixed)
            image = Image.composite(Image.blend(original, tint, .67), background, Image.fromarray(area))
            page.paste(image.crop(crop).resize((tile, height), Image.Resampling.LANCZOS), (x,y+22))
            draw.text((x,y), label, fill="#fbf5ec", font=font(16,True))
            stats[label] = int(area.sum())
        page.save(output / f"{key}.png", optimize=True)
    return stats


def resize_controls(output):
    """Native size and analysis normalization controls from deterministic resampling only."""
    settings = read_json(FOLDER / "settings.json")
    config = read_json(FOLDER / "scoring.json")["automation"]
    truth = ground_truth(VERSION)
    with Image.open(ORIGINAL) as original:
        base = original.convert("RGB")
    reports = {}
    for slug, size in settings["pilot_native_resolution"].items():
        control, _ = normalize_image(base, tuple(size))
        report, _, _ = evaluate(base, control, truth, scoring=config)
        reports[slug] = report
        control.save(output / f"{slug}.png")
    (output / "reports.json").write_text(json.dumps(reports, indent=2) + "\n", encoding="utf-8")
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("check", "render", "masks", "resize-controls"))
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    plans = candidate()
    verify_plans(plans)
    if args.command == "render":
        for name, payload in (("PROMPTS.md", rendered(plans)), ("CHANGELOG.md", changes(plans))):
            (FOLDER / name).write_bytes(payload.encode("utf-8"))
    if args.command == "masks":
        areas = overlay_scopes(plans, args.out or FOLDER / "overlays")
        print(f"{len(areas)} original-fixture mask previews.")
    if args.command == "resize-controls":
        target = args.out or ROOT / "runs" / "v2-resize-controls"
        target.mkdir(parents=True, exist_ok=True)
        print(f"{len(resize_controls(target))} resize-only fixture controls.")
    if args.command == "check":
        for name, payload in (("PROMPTS.md", rendered(plans)), ("CHANGELOG.md", changes(plans))):
            if (FOLDER / name).read_text(encoding="utf-8") != payload:
                raise ValueError(f"{name} differs from the canonical prompt files.")
    print("Verified 125 requests per model and 375 total, offline.")


if __name__ == "__main__":
    main()
