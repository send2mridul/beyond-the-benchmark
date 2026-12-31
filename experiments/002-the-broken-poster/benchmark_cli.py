"""Command-line dispatch separate from the local single-image evaluator."""
import argparse
from contextlib import nullcontext
from pathlib import Path

from evaluation.archive_views import build_archive_views
from evaluation.artifacts import RoundStore, read_json
from evaluation.regions import ROOT, ground_truth, region_shapes, verify_original
from benchmark import (PILOT, PILOT_MODELS, RUNS, TRACKS, WAVESPEED_NANO, WAVESPEED_NANO_COHORT,
                       WAVESPEED_NANO_PILOT_DIGEST, archive_root, document_hash,
                       evaluate_model, import_publication, protocol_rows, registry, resume_poll, run_model, safe_failure)


def validate_rows(rows, count, version=None):
    truth = ground_truth(version)
    regions = ({name for name, _ in region_shapes(truth)} | {r["id"] for r in truth["background_samples"]}
               | set(truth.get("edit_scopes", {})))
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
    for slug, digest in {**PILOT_MODELS, WAVESPEED_NANO: WAVESPEED_NANO_PILOT_DIGEST}.items():
        if document_hash(models[slug]) != digest:
            raise ValueError("Pilot model settings changed.")
    validate_rows(protocol_rows(PILOT, "sequential"), 3)
    print("Pilot plan verified | 3 rounds | 3 registered pilot models | default offline")
    folder = ROOT / "protocols" / "v1"
    if (folder / "manifest.json").is_file():
        for track, count in (("sequential", 100), ("combined", 5), ("reversible", 20)):
            validate_rows(protocol_rows("v1", track), count)
        print("Formal v1 draft verified | 100 sequential + 5 combined + 20 reversible | draft")
    if (ROOT / "protocols" / "v2" / "manifest.json").is_file():
        from protocol_review import candidate, verify_plans

        verify_plans(candidate())
        print("Formal v2 candidate verified | 125 per model | 375 total | draft")
    for spec in models.values():
        store = RoundStore(archive_root(PILOT, spec["slug"]), "sequential", spec["slug"])
        store.verify_chain(info["sha256"])
    return 0


def selected_models(args, models):
    if args.model and args.model not in models:
        raise ValueError("Model slug is absent from the registry.")
    if args.model:
        return [models[args.model]]
    if args.cohort:
        return [models[slug] for slug in WAVESPEED_NANO_COHORT]
    if args.command == "pilot":
        return [models[slug] for slug in PILOT_MODELS]
    return list(models.values())


def collect_if_complete(version):
    from run_evidence import collect_evidence, complete_formal_archive

    if complete_formal_archive(version):
        try:
            collect_evidence(version, RUNS / "evidence" / version)
        except Exception as exc:
            print(f"Evidence export stopped: {safe_failure(exc)}. Recover with the offline collect-evidence command.")
            return 1
    return 0


def command_line(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=(
        "list-models", "validate", "pilot", "run", "evaluate", "compare", "resume", "collect-evidence", "pack-private"))
    models_group = parser.add_mutually_exclusive_group()
    models_group.add_argument("--model")
    models_group.add_argument("--all", action="store_true")
    models_group.add_argument("--cohort", choices=("wavespeed-nano-banana",))
    parser.add_argument("--protocol")
    parser.add_argument("--track", choices=TRACKS, default="sequential")
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--verified-google-free", action="store_true")
    parser.add_argument("--verified-openai-credit", action="store_true")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--archive", type=Path, help="Override the archive for offline reading only")
    parser.add_argument("--authorization", type=Path, help="Local approved formal-run budget document")
    parser.add_argument("--no-timelapses", action="store_true", help="Skip video encoding during offline evidence export")
    args = parser.parse_args(argv)
    models = registry()
    if args.command == "list-models":
        for spec in models.values():
            print(f'{spec["slug"]:18} {spec["provider"]:20} {spec["model"]}')
        return 0
    if args.command == "validate":
        return validate()
    if args.command == "pack-private":
        if args.live or not args.model or not args.out:
            parser.error("Specify one model and a local private --out folder.")
        from evaluation.private_review import prepare_zip

        version = args.protocol or "v2"
        original = verify_original()["sha256"]
        root = args.archive or archive_root(version, args.model)
        tracks = [(RoundStore(root, kind, args.model), protocol_rows(version, track)) for track, kind in TRACKS.items()]
        prepare_zip(args.out, args.model, tracks, original)
        print("Prepared local candidate archive. No uploads.")
        return 0
    if args.command == "collect-evidence":
        if args.live or args.model or args.cohort:
            parser.error("Collect evidence from the three selected archives without live generation.")
        from run_evidence import collect_evidence

        version = args.protocol or "v1"
        protocol_rows(version, "sequential")
        collect_evidence(version, args.out or RUNS / "evidence" / version,
                         videos=not args.no_timelapses, root=args.archive)
        return 0
    if args.command in {"run", "resume"} and not args.model:
        parser.error("Specify exactly one --model.")
    version = args.protocol or ("v1" if args.command == "run" else PILOT)
    if args.cohort and (args.command != "compare" or version != PILOT or args.archive is not None):
        parser.error("The WaveSpeed Nano Banana cohort compares the default pilot archives offline.")
    if args.command == "pilot" and (version != PILOT or args.track != "sequential"):
        parser.error("The authorized pilot uses its separate three-round protocol.")
    if args.command == "run" and version == PILOT:
        parser.error("Use the pilot command for the three-round pilot.")
    rows = protocol_rows(version, args.track)
    entries = selected_models(args, models)
    if args.live and args.archive:
        parser.error("Live requests must use the persistent default run archive.")
    if version == PILOT and args.command == "compare" and not args.cohort and not args.model:
        entries = [spec for spec in entries if spec["slug"] != WAVESPEED_NANO]
    root = args.archive or archive_root(version, args.model)
    out = args.out or RUNS / "reports" / (f"{PILOT}-{WAVESPEED_NANO}" if args.cohort else root.name)
    if args.command in {"pilot", "run"}:
        validate_rows(rows, 3 if args.command == "pilot" else len(rows), version)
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
            if spec["slug"] not in WAVESPEED_NANO_COHORT:
                parser.error("This study authorizes only its three selected provider routes.")
            if (authorization["model"] != spec["slug"] or authorization["protocol_sha256"] != document_hash(manifest)
                    or authorization["registry_sha256"] != document_hash(spec)):
                parser.error("The budget authorization does not match the selected model and version.")
            grant = authorization["budget"]
            if grant["maximum"] < spec["reserve_micro_usd"] or any(
                    type(value) is not int or value < 0 for value in grant.values()):
                parser.error("Invalid cost reservation or request cap.")
            if version == "v2":
                settings = read_json(ROOT / "protocols" / version / "settings.json")
                wallet_cap = settings["wallet_caps_micro_usd"][spec["provider"]]
                if (manifest["provider_sha256"].get(spec["slug"]) != document_hash(spec)
                        or grant["cap"] > wallet_cap or grant["total_cap"] > settings["total_cap_micro_usd"]
                        or grant["per_model_limit"] > sum(settings["request_counts"].values())
                        or grant["total_limit"] > manifest["total_requests"]):
                    parser.error("Budget or route exceeds the v2 protocol.")
                siblings = [key for key in manifest["cohort"] if models[key]["provider"] == spec["provider"]]
                grant = {**grant, "wallet_models": siblings, "wallet_cap": wallet_cap}
        status = 0
        from run_evidence import record_terminal

        for spec in entries:
            record = record_terminal(root, spec["slug"], args.track) if args.command == "run" else nullcontext()
            with record:
                try:
                    run_model(spec, version, args.track, rows, root, pilot_live=args.command == "pilot",
                              google_free=args.verified_google_free, openai_credit=args.verified_openai_credit,
                              authorization=grant)
                except Exception as exc:
                    print(f'{spec["name"]} | stopped | {safe_failure(exc)}', flush=True)
                    status = 1
        return collect_if_complete(version) if not status and args.command == "run" else status

    if args.command == "resume":
        if not args.live:
            spec, = entries
            store = RoundStore(root, TRACKS[args.track], spec["slug"])
            print(store.verify_chain(verify_original()["sha256"]))
            print("Offline status check. Pass --live to poll an existing WaveSpeed job only.")
            return 0
        spec, = entries
        from run_evidence import record_terminal

        record = record_terminal(root, spec["slug"], args.track) if version != PILOT else nullcontext()
        with record:
            try:
                print(resume_poll(spec, version, args.track, root))
            except Exception as exc:
                print(f'{spec["name"]} | stopped | {safe_failure(exc)}', flush=True)
                return 1
        return collect_if_complete(version) if version != PILOT else 0

    if args.archive is None:
        public = ROOT / "pilot" if version == PILOT else ROOT / "results" / version / args.track
        import_publication(public, archive_root(version), args.track)
    if args.command == "evaluate":
        for spec in entries:
            source = args.archive or archive_root(version, spec["slug"])
            result = evaluate_model(spec, version, args.track, source, out)
            print(f'{spec["name"]} | {len(result)} rounds recalculated locally', flush=True)
        return 0

    private_pilot = version == PILOT and not args.cohort and (root / "sequential" / "nano-banana-2").is_dir()
    archives = {WAVESPEED_NANO: archive_root(PILOT, WAVESPEED_NANO)} if args.cohort else None
    subtitle = "Qwen and Nano Banana 2 via WaveSpeedAI · GPT Image 2 via OpenAI" if args.cohort else "Pixel Pier Coffee Club"
    completed = build_archive_views(root, out, TRACKS[args.track], models=entries, include_incomplete=private_pilot,
                                    model_archives=archives, subtitle=subtitle, version=version)
    for slug, count in completed.items():
        print(f'{slug} | {count} archived rounds', flush=True)
    return 0
