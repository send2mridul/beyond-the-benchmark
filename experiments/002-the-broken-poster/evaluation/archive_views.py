"""Derive publication assets from verified, completed rounds only."""
from io import BytesIO
from itertools import chain
import os
from pathlib import Path
import subprocess
from tempfile import NamedTemporaryFile, TemporaryDirectory

from PIL import Image

from .artifacts import MODELS, RoundStore, immutable_write, read_json
from .presentation import MODEL_NAMES, comparison, heatmap, zoom
from .regions import ground_truth, ORIGINAL, sha256, verify_original
from .vision import normalize_image, visual_metrics

MILESTONES = (1, 5, 10, 20, 25, 50, 75, 100)
PROGRESSION = (1, 10, 25, 50, 75, 100)
ZOOM_REGIONS = ("price", "coupon", "time", "qr_quiet", "lens", "metal", "latte", "trees",
                "lake", "experience", "sky")


def windows_long_path(path):
    if os.name != "nt":
        return path
    absolute = os.path.abspath(path)
    if absolute.startswith("\\\\?\\"):
        return Path(absolute)
    if absolute.startswith("\\\\"):
        return Path("\\\\?\\UNC\\" + absolute[2:])
    return Path("\\\\?\\" + absolute)


def publish_png(path, image):
    out = BytesIO()
    image.save(out, "PNG")
    payload = out.getvalue()
    if path.is_file():
        if path.read_bytes() != payload:
            raise ValueError("A derived artifact already exists with different bytes. Use a new archive view.")
        return
    immutable_write(path, payload)


def prior_image(store, input_round, reference):
    if input_round == 0:
        return reference
    prior = store.completed(input_round)
    with Image.open(store.path_for(input_round) / prior["output"]) as image:
        return image.convert("RGB")


def write_timelapse(path, frames, *, count, seconds):
    """Encode actual sampled rounds with holds. No interpolation or generation."""
    if path.exists():
        raise FileExistsError(path)
    frames = iter(frames)
    first = next(frames)
    path.parent.mkdir(parents=True, exist_ok=True)
    fps = 24
    repeats = max(1, round(seconds * fps / count))
    width, height = first.size
    # The sink is locally supplied; ffmpeg never sees provider credentials or URLs.
    with TemporaryDirectory(dir=path.parent) as folder:
        temporary = Path(folder) / "timelapse.mp4"
        with subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-n",
                "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}", "-r", str(fps), "-i", "-",
                "-an", "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                "-movflags", "+faststart", str(temporary)], stdin=subprocess.PIPE) as process:
            with process.stdin as stream:
                for frame in chain((first,), frames):
                    if frame.size != (width, height):
                        raise ValueError("Timelapse frames must use one canvas.")
                    pixels = frame.convert("RGB").tobytes()
                    for _ in range(repeats):
                        stream.write(pixels)
            if process.wait() != 0:
                raise RuntimeError("Local ffmpeg export failed.")
        os.link(temporary, path)


def video_frames(stores, reference, labels, rounds):
    yield comparison([reference] * len(stores), labels, "Original", "Pixel Pier Coffee Club")[0]
    for number in range(1, rounds + 1):
        records = [store.completed(number) for store in stores]
        images = [Image.open(store.path_for(number) / record["output"]).convert("RGB")
                  for store, record in zip(stores, records)]
        prompt = records[0]["prompt"].strip().splitlines()[0]
        if any(record["prompt"] != records[0]["prompt"] for record in records[1:]):
            prompt = "Provider prompts differ. See the round manifests."
        descriptor = prompt[:70] + "…" if len(prompt) > 70 else prompt
        yield comparison(images, labels, f"Edit {number:03}", descriptor)[0]


def build_archive_views(raw, out, kind, *, timelapses=False, models=None, include_incomplete=False,
                        model_archives=None, subtitle="Pixel Pier Coffee Club", version=None):
    """Run repeatedly as rounds complete. Only render genuine, hash-verified outputs."""
    out = windows_long_path(out)
    source = verify_original()
    reference, truth = Image.open(ORIGINAL).convert("RGB"), ground_truth(version)
    original_path = raw / "original" / "original.png"
    original_bytes = ORIGINAL.read_bytes()
    if original_path.is_file():
        if sha256(original_path.read_bytes()) != source["sha256"]:
            raise ValueError("Original archival copy differs from the fixture.")
    else:
        immutable_write(original_path, original_bytes)

    models = models or [{"slug": slug, "name": name} for slug, name in zip(MODELS, MODEL_NAMES)]
    archives = model_archives or {}
    stores = [RoundStore(archives.get(spec["slug"], raw), kind, spec["slug"]) for spec in models]
    chains = [store.verify_chain(source["sha256"]) for store in stores]
    completed = [sum(state == "complete" for state in chain) for chain in chains]
    labels = [spec["name"] for spec in models]
    publication = out / "publication-assets"
    publish_png(publication / "full-resolution-evidence" / "original.png", reference)
    confirmed = set()
    for model, store, count in zip(labels, stores, completed):
        images_for_progression = [reference]
        rounds_for_progression = ["Original"]
        for number in range(1, count + 1):
            record = store.completed(number)
            archive_image = Image.open(store.path_for(number) / record["output"]).convert("RGB")
            if number in PROGRESSION:
                images_for_progression.append(archive_image)
                rounds_for_progression.append(f"Edit {number}")
            normalized, _ = normalize_image(archive_image, reference.size)
            previous, _ = normalize_image(prior_image(store, record.get("input_round", number - 1), reference),
                                          reference.size)
            exclusions = record.get("options", {}).get("edited_regions", [])
            _, delta, protected = visual_metrics(reference, normalized, truth, exclusions)
            _, previous_delta, _ = visual_metrics(previous, normalized, truth)
            folder = out / "heatmaps" / kind / store.model / f"round-{number:03}"
            publish_png(folder / "original-vs-current.png", heatmap(delta))
            publish_png(folder / "previous-vs-current.png", heatmap(previous_delta))
            publish_png(folder / "protected-original-vs-current.png", heatmap(delta, protected))
            publish_png(folder / "outside-requested-edit.png", heatmap(previous_delta, protected))
            review_path = store.path_for(number) / "human-review.json"
            findings = read_json(review_path).get("confirmed_findings", {}) if review_path.is_file() else {}
            if findings:
                confirmed.add(number)
            if number in MILESTONES or findings:
                folder = out / "zoom" / kind / store.model / f"round-{number:03}"
                boxes = {field["id"]: field["box"] for field in truth["fields"]}
                for region in truth["regions"]:
                    points = [point for contour in region["polygons"] for point in contour]
                    xs, ys = zip(*points)
                    boxes[region["id"]] = (min(xs), min(ys), min(max(xs)+1, reference.width), min(max(ys)+1, reference.height))
                for name in ZOOM_REGIONS:
                    publish_png(folder / f"{name}.png", zoom(reference, normalized, boxes[name], name.replace("_", " ")))
                    finding = findings.get(name)
                    if isinstance(finding, str) and finding.strip():
                        publish_png(folder / f"{name}-confirmed.png", zoom(reference, normalized, boxes[name],
                                    f"{name.replace('_', ' ')} · {finding.strip()[:56]}"))
        if count:
            last = store.completed(count)
            image = Image.open(store.path_for(count) / last["output"]).convert("RGB")
            final, _ = comparison([reference, image], ["Original", model], model,
                                  f"Original and last available edit ({count})")
            publish_png(out / "comparisons" / kind / store.model / f"original-vs-{count:03}.png", final)
            for audience, columns in (("linkedin-carousel", 3), ("medium-illustrations", 2)):
                snapshot, _ = comparison(images_for_progression, rounds_for_progression, model,
                                         f"Progression through edit {count}", columns=columns)
                target = publication / audience / kind / store.model / f"progression-through-{count:03}.png"
                publish_png(target, snapshot)

    cohort = [(store, label, count) for store, label, count in zip(stores, labels, completed)
              if count or include_incomplete]
    matched = min((count for _, _, count in cohort), default=0)
    max_round = max(completed, default=0) if include_incomplete else matched
    pilot = raw.name == "pilot-v1"
    cohort_path = Path() if tuple(store.model for store, _, _ in cohort) == MODELS else Path(
        sha256("|".join(store.model for store, _, _ in cohort).encode())[:12])
    for number in range(1, max_round + 1):
        images = [Image.open(store.path_for(number) / store.completed(number)["output"]).convert("RGB")
                  if count >= number else None for store, _, count in cohort]
        captions = [label for _, label, _ in cohort]
        plain_mode = "three" if len(images) == 3 else f"{len(images)}-models"
        reference_mode = "four" if len(images) == 3 else f"{len(images)}-models-with-original"
        for mode, specimens, names in ((plain_mode, images, captions),
                                       (reference_mode, [reference, *images], ["Original", *captions])):
            page, _ = comparison(specimens, names, f'{"Pilot round" if pilot else "Edit"} {number:03}',
                                 subtitle)
            path = out / "comparisons" / kind / cohort_path / f"round-{number:03}-{mode}.png"
            publish_png(path, page)
            if number in MILESTONES or number in confirmed:
                audience = "linkedin-comparisons" if mode == plain_mode else "github-documentation"
                publish_png(publication / audience / kind / cohort_path / f"round-{number:03}-{mode}.png", page)
    if timelapses:
        for store, count, label in zip(stores, completed, labels):
            if not count:
                continue
            for tag, seconds in (("short", 20), ("review", 60)):
                frames = video_frames([store], reference, [label], count)
                path = publication / "timelapse-videos" / kind / f"{store.model}-through-{count:03}-{tag}.mp4"
                if not path.exists():
                    write_timelapse(path, frames, count=count + 1, seconds=seconds)
        if matched:
            for tag, seconds in (("short", 20), ("review", 60)):
                frames = video_frames([store for store, _, _ in cohort], reference, [label for _, label, _ in cohort], matched)
                path = publication / "timelapse-videos" / kind / f"synchronized-through-{matched:03}-{tag}.mp4"
                if not path.exists():
                    write_timelapse(path, frames, count=matched + 1, seconds=seconds)
    visual_index = [
        "# Pixel Pier visual assets", "",
        "| File | Subject | Placement |", "|---|---|---|",
    ]
    placements = {
        "linkedin-carousel": "Model progression carousel",
        "medium-illustrations": "Model progression in the article",
        "linkedin-comparisons": "Three-model comparison post",
        "github-documentation": "Source alongside all three edits",
        "timelapse-videos": "Round-by-round motion evidence",
        "full-resolution-evidence": "Original fixture reference",
    }
    for path in sorted(publication.rglob("*")):
        if path.suffix not in (".png", ".mp4"):
            continue
        relative = path.relative_to(publication)
        visual_index.append(f"| [{path.name}]({relative.as_posix()}) | {path.stem.replace('-', ' ')} | {placements[relative.parts[0]]} |")
    index_text = "\n".join(visual_index) + "\n"
    with NamedTemporaryFile(dir=publication, delete=False) as file:
        index_file = Path(file.name)
        file.write(index_text.encode("utf-8"))
    try:
        index_file.replace(publication / "VISUAL-ASSET-INDEX.md")
    finally:
        index_file.unlink(missing_ok=True)
    return dict(zip((store.model for store in stores), completed))
