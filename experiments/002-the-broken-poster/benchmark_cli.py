"""Command-line dispatch separate from the local single-image evaluator."""
import argparse
from pathlib import Path

from evaluation.archive_views import build_archive_views
from evaluation.artifacts import RoundStore, read_json
from evaluation.regions import ROOT, ground_truth, region_shapes, verify_original
from benchmark import (PILOT, PILOT_MODELS, RUNS, TRACKS, archive_root, document_hash,
                       evaluate_model, import_publication, protocol_rows, registry, resume_poll, run_model, safe_failure)


def validate_rows(rows, count):
    truth = ground_truth()
    regions = {name for name, _ in region_shapes(truth)} | {r["id"] for r in truth["background_samples"]}
    for number, row in enumerate(rows, 1):
        if (row["round"] != number or not 0 <= row["input_round"] < number
                or not row["prompt"].strip() or not set(row["allowed_edit_regions"]) <= regions
                or not row["criteria"] or type(row["human_validation"]) is not bool):
            raise ValueError(f"Invalid round {number}.")
    if len(rows) != count or len({row["prompt"] for row in rows}) != count:
        raise ValueError("Unexpected number of distinct prompts.")


def validate():
    info = verify_original()
    print(f'Canonical PNG verified | {info["width"]} × {info["height"]} | {info["sha256"]}')
    models = registry()
    for slug, digest in PILOT_MODELS.items():
        if document_hash(models[slug]) != digest:
            raise ValueError("Pilot model settings changed.")
    validate_rows(protocol_rows(PILOT, "sequential"), 3)
    print("Pilot plan verified | 3 rounds | 3 registered pilot models | default offline")
    folder = ROOT / "protocols" / "v1"
    if (folder / "manifest.json").is_file():
        for track, count in (("sequential", 100), ("combined", 5), ("reversible", 20)):
            validate_rows(protocol_rows("v1", track), count)
        print("Formal v1 draft verified | 100 sequential + 5 combined + 20 reversible | draft")
    for spec in models.values():
        store = RoundStore(archive_root(PILOT), "sequential", spec["slug"])
        store.verify_chain(info["sha256"])
    return 0


def selected_models(args, models):
    if args.model and args.model not in models:
        raise ValueError("Model slug is absent from the registry.")
    if args.model:
        return [models[args.model]]
    if args.command == "pilot":
        return [models[slug] for slug in PILOT_MODELS]
    return list(models.values())


def command_line(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("list-models", "validate", "pilot", "run", "evaluate", "compare", "resume"))
    models_group = parser.add_mutually_exclusive_group()
    models_group.add_argument("--model")
    models_group.add_argument("--all", action="store_true")
    parser.add_argument("--protocol")
    parser.add_argument("--track", choices=TRACKS, default="sequential")
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--verified-google-free", action="store_true")
    parser.add_argument("--verified-openai-credit", action="store_true")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--archive", type=Path, help="Override the archive for offline reading only")
    parser.add_argument("--authorization", type=Path, help="Local approved formal-run budget document")
    args = parser.parse_args(argv)
    models = registry()
    if args.command == "list-models":
        for spec in models.values():
            print(f'{spec["slug"]:18} {spec["provider"]:20} {spec["model"]}')
        return 0
    if args.command == "validate":
        return validate()
    if args.command in {"run", "resume"} and not args.model:
        parser.error("Specify exactly one --model.")
    version = args.protocol or ("v1" if args.command == "run" else PILOT)
    if args.command == "pilot" and (version != PILOT or args.track != "sequential"):
        parser.error("The authorized pilot uses its separate three-round protocol.")
    if args.command == "run" and version == PILOT:
        parser.error("Use the pilot command for the three-round pilot.")
    rows = protocol_rows(version, args.track)
    entries = selected_models(args, models)
    if args.live and args.archive:
        parser.error("Live requests must use the persistent default run archive.")
    root = args.archive or archive_root(version)
    out = args.out or RUNS / "reports" / version
    if args.command in {"pilot", "run"}:
        validate_rows(rows, 3 if args.command == "pilot" else len(rows))
        print(f'{version} | {args.track} | {len(rows)} rounds per selected model | {"LIVE" if args.live else "OFFLINE"}',
              flush=True)
        if not args.live:
            for spec in entries:
                print(f'{spec["name"]} | plan only | {spec["model"]}')
            return 0
        grant = None
        if args.command == "run":
            manifest = read_json(ROOT / "protocols" / version / "manifest.json")
            if manifest["status"] != "approved" or not args.authorization:
                print("Formal generation is disabled until protocol approval and a local budget are recorded.")
                return 1
            authorization = read_json(args.authorization)
            spec, = entries
            if (authorization["model"] != spec["slug"] or authorization["protocol_sha256"] != document_hash(manifest)
                    or authorization["registry_sha256"] != document_hash(spec)):
                parser.error("The budget authorization does not match the selected model and version.")
            grant = authorization["budget"]
            if grant["maximum"] < spec["reserve_micro_usd"] or any(
                    type(value) is not int or value < 0 for value in grant.values()):
                parser.error("Invalid cost reservation or request cap.")
        status = 0
        for spec in entries:
            try:
                run_model(spec, version, args.track, rows, root, pilot_live=args.command == "pilot",
                          google_free=args.verified_google_free, openai_credit=args.verified_openai_credit,
                          authorization=grant)
            except Exception as exc:
                print(f'{spec["name"]} | stopped | {safe_failure(exc)}', flush=True)
                status = 1
        return status

    if args.command == "resume":
        if not args.live:
            spec, = entries
            store = RoundStore(root, TRACKS[args.track], spec["slug"])
            print(store.verify_chain(verify_original()["sha256"]))
            print("Offline status check. Pass --live to poll an existing WaveSpeed job only.")
            return 0
        spec, = entries
        try:
            print(resume_poll(spec, version, args.track, root))
        except Exception as exc:
            print(f'{spec["name"]} | stopped | {safe_failure(exc)}', flush=True)
            return 1
        return 0

    if args.archive is None:
        public = ROOT / "pilot" if version == PILOT else ROOT / "results" / version / args.track
        import_publication(public, root, args.track)
    if args.command == "evaluate":
        for spec in entries:
            result = evaluate_model(spec, version, args.track, root, out)
            print(f'{spec["name"]} | {len(result)} rounds recalculated locally', flush=True)
        return 0

    private_pilot = version == PILOT and (root / "sequential" / "nano-banana-2").is_dir()
    completed = build_archive_views(root, out, TRACKS[args.track], models=entries, include_incomplete=private_pilot)
    for slug, count in completed.items():
        print(f'{slug} | {count} archived rounds', flush=True)
    return 0
