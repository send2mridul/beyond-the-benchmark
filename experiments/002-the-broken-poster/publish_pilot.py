"""Create the reviewed, portable public pilot archive from completed local rounds."""

import argparse
from pathlib import Path
from PIL import Image

from benchmark import PILOT, archive_root, document_hash, protocol_rows, registry
from evaluation.artifacts import RoundStore, immutable_write, read_json, save_json
from evaluation.presentation import comparison, scale_width
from evaluation.regions import ORIGINAL, ROOT, verify_original

PUBLIC_MODELS = ("qwen-image-3.5", "gpt-image-2")


def export_pilot(archive, reports, public, previews):
    original = verify_original()
    rows = protocol_rows(PILOT, "sequential")
    config = registry()
    published = {}
    paths = {}
    for model in PUBLIC_MODELS:
        store = RoundStore(archive, "sequential", model)
        states = store.verify_chain(original["sha256"])
        if states != ["complete"] * len(rows):
            raise ValueError("Expected three complete, verified rounds for each public model.")
        metrics = read_json(reports / model / "metrics.json")
        if len(metrics) != len(rows):
            raise ValueError("Expected one evaluated record per round.")
        published[model] = list(range(1, len(rows) + 1))
        for number, packet in enumerate(metrics, 1):
            record = store.completed(number)
            if (packet["generation"] != record or packet["human_review"]["status"] != "reviewed"
                    or record["protocol_sha256"] != document_hash(rows)
                    or record["registry_sha256"] != document_hash(config[model])):
                raise ValueError("Publication metrics, review or protocol do not match the archive.")
            name = record["output"]
            src, dst = store.path_for(number) / name, public / model / name
            immutable_write(dst, src.read_bytes())
            save_json(public / model / f"round-{number:03}.json", packet)
            paths[model, number] = dst
    save_json(public / "manifest.json", {
        "version": PILOT, "track": "sequential", "fixture_sha256": original["sha256"],
        "protocol_rows_sha256": document_hash(rows), "models": published,
        "members": "Each model directory pairs the native image with a round JSON containing its SHA-256, lineage and evaluation.",
    })
    with Image.open(ORIGINAL) as fixture:
        for number in range(1, len(rows) + 1):
            with Image.open(paths[PUBLIC_MODELS[0], number]) as left, Image.open(paths[PUBLIC_MODELS[1], number]) as right:
                panel, _ = comparison([left, fixture, right], [config[PUBLIC_MODELS[0]]["name"],
                    "Original reference", config[PUBLIC_MODELS[1]]["name"]], f"Pilot round {number:03}",
                    "Public preview · Original poster at centre")
                previews.mkdir(parents=True, exist_ok=True)
                target = previews / f"round-{number:03}.png"
                if target.exists():
                    raise FileExistsError(target)
                scale_width(panel, 1100).save(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=archive_root(PILOT))
    parser.add_argument("--reports", type=Path, default=ROOT / "runs" / "benchmark" / "reports" / PILOT)
    parser.add_argument("--public", type=Path, required=True)
    parser.add_argument("--previews", type=Path, required=True)
    args = parser.parse_args()
    export_pilot(args.archive, args.reports, args.public, args.previews)
