"""Prepare local blinded review sheets and candidate per-model release archives."""
import json
from pathlib import Path
from random import Random
from secrets import randbits
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image

from .archive_views import prior_image, publish_png, windows_long_path
from .artifacts import read_json, save_json
from .presentation import comparison
from .regions import ORIGINAL, sha256, verify_original


def blind_review(destination, private_key, specimens, track):
    """Keep the assignment key outside the reviewer-facing folder."""
    destination = windows_long_path(destination)
    private_key = windows_long_path(private_key)
    reference = Image.open(ORIGINAL).convert("RGB")
    counts = [len(store.verify_chain(verify_original()["sha256"])) for _, store in specimens]
    rounds = [(number, [(spec, store, store.completed(number)) for spec, store in specimens
                        if store.state(number) == "complete"])
              for number in range(1, min(counts, default=0) + 1)]
    rounds = [(number, entries) for number, entries in rounds if len(entries) == len(specimens)]
    if not rounds:
        return 0
    if private_key.is_file():
        seed = read_json(private_key)["seed"]
    else:
        seed = randbits(64)
    randomizer = Random(seed)
    order = {}
    for number, entries in rounds:
        randomizer.shuffle(entries)
        letters = [chr(ord("A") + index) for index in range(len(entries))]
        order[str(number)] = dict(zip(letters, [store.model for _, store, _ in entries]))
    if not private_key.is_file():
        save_json(private_key, {"seed": seed, "assignments": order})
    elif read_json(private_key)["assignments"] != order:
        raise ValueError("Blinding assignments differ. Start a new evidence snapshot.")
    for number, entries in rounds:
        roster = []
        letters = list(order[str(number)])
        for label, (_, store, record) in zip(letters, entries):
            with Image.open(store.path_for(number) / record["output"]) as image:
                output = image.convert("RGB")
            roster.append(output)
            predecessor = prior_image(store, record["input_round"], reference)
            pair = comparison([predecessor, output], ["Input", f"Output {label}"], f"{track.title()} {number:03}",
                              "Review the edit against its actual input.")[0]
            publish_png(destination / f"round-{number:03}" / f"{label}.png", pair)
        panel = comparison([reference, *roster], ["Original", *letters], f"{track.title()} {number:03}",
                           "Review protected text, layout and image details.")[0]
        publish_png(destination / f"round-{number:03}" / "comparison.png", panel)
    return len(rounds)


def prepare_zip(folder, slug, tracks, original_hash):
    """Create an unuploaded archive only from verified full tracks."""
    if not tracks:
        raise ValueError("No tracks supplied.")
    target = windows_long_path(folder / f"{slug}.zip")
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as staging:
        draft = Path(staging) / "archive.zip"
        members = {}
        with ZipFile(draft, "w", compression=ZIP_DEFLATED) as archive:
            for store, plan in tracks:
                if store.model != slug or store.verify_chain(original_hash) != ["complete"] * len(plan):
                    raise ValueError(f"{slug} {store.kind} is incomplete.")
                for number in range(1, len(plan) + 1):
                    result = store.completed(number)
                    path = store.path_for(number)
                    names = (result["output"], "intent.json", "result.json", "evaluation.json", "human-review.json")
                    for name in names:
                        if not (path / name).is_file():
                            if name in {"evaluation.json", "human-review.json"}:
                                continue
                            raise ValueError(f"Missing archive member {name}.")
                        member = f"{store.kind}/{path.name}/{name}"
                        data = (path / name).read_bytes()
                        archive.writestr(member, data)
                        members[member] = sha256(data)
            archive.writestr("archive-manifest.json", json.dumps(
                {"state":"private release candidate","model":slug,"fixture_sha256":original_hash,"members_sha256":members},
                indent=2))
        if target.exists():
            with ZipFile(target) as saved:
                if json.loads(saved.read("archive-manifest.json"))["members_sha256"] != members:
                    raise FileExistsError("Existing ZIP has different members. Choose a new private destination.")
                if any(sha256(saved.read(name)) != digest for name, digest in members.items()):
                    raise ValueError("Existing ZIP failed its file hashes.")
        else:
            draft.rename(target)
    return target
