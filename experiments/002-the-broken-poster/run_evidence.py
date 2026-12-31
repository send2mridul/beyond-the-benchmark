"""Local transcript capture and evidence export from already archived outputs."""

from contextlib import contextmanager, redirect_stderr, redirect_stdout
from datetime import datetime, timezone
import os
from pathlib import Path
import re
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont
from evaluation.archive_views import build_archive_views, windows_long_path
from evaluation.artifacts import RoundStore
from evaluation.presentation import font
from evaluation.private_review import blind_review
from evaluation.regions import sha256, verify_original
from benchmark import PILOT, TRACKS, WAVESPEED_NANO_COHORT, archive_root, evaluate_model, protocol_rows, registry

PRIVATE_TEXT = re.compile(
    r"(?i)Bearer\s+[\w.-]+|\b(?:sk-proj-|AIza)[\w-]+|[\w.+-]+@[\w.-]+\.[a-z]{2,}"
    r"|https?://[^\s]+[?][^\s]+|[A-Z]:[\\/]Users[\\/][^\\/\s]+")


class Transcript:
    def __init__(self, stream, file):
        self.stream, self.file = stream, file

    def write(self, text):
        self.file.write(PRIVATE_TEXT.sub("[redacted]", text))
        self.file.flush()
        return self.stream.write(text)

    def flush(self):
        self.file.flush()
        self.stream.flush()


@contextmanager
def record_terminal(root, model, track):
    """Record actual formal runner output into a new local attempt file."""
    folder = root / "terminal" / track / model
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    with (folder / f"{stamp}-{os.getpid()}.txt").open("x", encoding="utf-8") as file:
        file.write(f"{stamp} UTC | {model} | {track} | Experiment 002\n")
        stdout, stderr = Transcript(sys.stdout, file), Transcript(sys.stderr, file)
        with redirect_stdout(stdout), redirect_stderr(stderr):
            try:
                yield
            finally:
                ended = datetime.now(timezone.utc).isoformat(timespec="seconds")
                file.write(f"\nSession ended {ended}\n")


def render_transcripts(source, out):
    """Render genuine recorded text in paginated PNGs. Native screenshots are distinct."""
    if not source.is_dir():
        return []
    mono = Path("C:/Windows/Fonts/consola.ttf")
    face = ImageFont.truetype(str(mono), 22) if mono.is_file() else font(22)
    paths = []
    for transcript in sorted(source.rglob("*.txt")):
        payload = transcript.read_text(encoding="utf-8")
        if PRIVATE_TEXT.search(payload):
            raise ValueError("A transcript contains unredacted private material.")
        lines = [line for event in payload.splitlines()
                 for line in (textwrap.wrap(event, width=110, replace_whitespace=False,
                                           drop_whitespace=False, break_long_words=True) or [""])]
        name = transcript.relative_to(source).with_suffix("")
        pages = out / name
        pages.mkdir(parents=True, exist_ok=True)
        for start in range(0, len(lines), 24):
            chunk = lines[start:start + 24]
            path = pages / f"page-{start // 24 + 1:03}.png"
            if not path.exists():
                image = Image.new("RGB", (1520, 100 + len(chunk) * 28), "#111821")
                draw = ImageDraw.Draw(image)
                draw.text((32, 22), "Pixel Pier · Rendered terminal transcript", fill="#9ab5c9", font=font(26))
                for index, line in enumerate(chunk):
                    draw.text((32, 64 + index * 28), line, fill="#e2eaf1", font=face)
                image.save(path)
            paths.append(path)
    return paths


def cohort_stores(version, track, *, root=None):
    models = registry()
    return [(models[slug], RoundStore(root or archive_root(version, slug), TRACKS[track], slug))
            for slug in WAVESPEED_NANO_COHORT]


def complete_formal_archive(version):
    original = verify_original()["sha256"]
    for track in TRACKS:
        expected = len(protocol_rows(version, track))
        for _, store in cohort_stores(version, track):
            if store.verify_chain(original) != ["complete"] * expected:
                return False
    return True


def collect_evidence(version, out, *, videos=True, root=None):
    """Build a local evidence snapshot from saved files. No credentials or generation calls."""
    out = windows_long_path(out)
    original = verify_original()["sha256"]
    source = root or archive_root(version)
    tracks = ("sequential",) if version == PILOT else tuple(TRACKS)
    renderings = render_transcripts(source / "terminal", out / "terminal-captures")
    counts = {}
    for track in tracks:
        selected = cohort_stores(version, track, root=root)
        statuses = [store.verify_chain(original) for _, store in selected]
        counts[track] = {store.model: states.count("complete") for (_, store), states in zip(selected, statuses)}
        if not any(counts[track].values()):
            continue
        parts = []
        for (_, store), states in zip(selected, statuses):
            for number, state in enumerate(states, 1):
                if state != "complete":
                    continue
                folder = store.path_for(number)
                parts.append(store.completed(number)["output_sha256"])
                review = folder / "human-review.json"
                if review.is_file():
                    parts.append(sha256(review.read_bytes()))
        name = sha256("|".join(parts).encode())[:12]
        destination = out / "snapshots" / track / name
        archives = {spec["slug"]: root or archive_root(version, spec["slug"]) for spec, _ in selected}
        for spec, _ in selected:
            evaluate_model(spec, version, track, archives[spec["slug"]], destination / "metrics")
        expected = len(protocol_rows(version, track))
        track_complete = all(states == ["complete"] * expected for states in statuses)
        build_archive_views(source, destination, TRACKS[track],
                            models=[spec for spec, _ in selected], model_archives=archives,
                            include_incomplete=True, timelapses=videos and track_complete, version=version)
        if version == "v2":
            blind_review(destination / "reviewer", out / "private-review-keys" / track / f"{name}.json", selected, track)
        print(f"{track} | {sum(counts[track].values())}/{expected * len(selected)} archived outputs | {name}")
    print(f"Rendered terminal transcript pages: {len(renderings)} | No provider calls.")
    return counts
