"""Versioned Pixel Pier runs. The default command path is offline."""

from contextlib import closing
import json
from pathlib import Path
import re
import sqlite3
import time

from PIL import Image

from evaluation.artifacts import FORMATS, RoundStore, immutable_write, read_json, save_json, utc_now
from evaluation.regions import ORIGINAL, ROOT, ground_truth, sha256, verify_original
from evaluation.vision import evaluate, normalize_image, visual_metrics
from providers.transport import (ADAPTERS, MIME, ProviderError, access_openai,
                                 balance_wavespeed, credential, wavespeed_result)

PILOT = "pilot-v1"
RUNS = ROOT / "runs" / "benchmark"
TRACKS = {"sequential": "sequential", "combined": "combined-edits", "reversible": "reversible-edits"}
PILOT_DIGEST = "1109704141fe9958792809892928380f44d0097e3e6f68f9e8bf6c03d02a88a7"
PILOT_MODELS = {
    "qwen-image-3.5": "21539631549bf7887b65e629b6de1a7636cdd60d31d3e29f152840c1a5b1c1e6",
    "nano-banana-2": "31aabfddb1fc5999938c132a26092020891c7fcd8846cb617e4d0e620ae48c48",
    "gpt-image-2": "0c7fa9d332e30734b1f1e59f430fd8095e22440a3a50f7aecf2e48e67614cd5b",
}
PILOT_TOTAL_CAP = 550_000


def document_hash(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8"))


def registry(path=None):
    config = read_json(path or ROOT / "providers" / "registry.json")
    models = {}
    for spec in config["models"]:
        slug = spec["slug"]
        if (slug in models or not re.fullmatch(r"[a-z0-9][a-z0-9.-]{0,79}", slug)
                or not spec["model"] or not spec["name"]):
            raise ValueError("Invalid or duplicate model registration.")
        models[slug] = spec
    return models


def protocol_rows(version, track):
    if version == PILOT:
        plan = read_json(ROOT / "protocols" / f"{PILOT}.json")
        if track != "sequential" or document_hash(plan) != PILOT_DIGEST:
            raise ValueError("Pilot prompt or track does not match the authorized plan.")
    else:
        if not re.fullmatch(r"v[1-9][0-9]*", version):
            raise ValueError("Protocol must be a declared version.")
        folder = ROOT / "protocols" / version
        index = read_json(folder / "manifest.json")
        for name, digest in index["sha256"].items():
            if Path(name).name != name or document_hash(read_json(folder / name)) != digest:
                raise ValueError("Formal protocol does not match its version manifest.")
        plan = read_json(folder / f"{track}.json")
    return plan["rounds"]


def ledger(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=15)
    db.execute("PRAGMA synchronous=FULL")
    db.execute("""CREATE TABLE IF NOT EXISTS dispatch (
        model TEXT, track TEXT, round INTEGER, maximum INTEGER, actual INTEGER,
        PRIMARY KEY (model, track, round))""")
    return db


def reserve_budget(path, model, track, number, *, maximum, cap, total_cap, per_model_limit, total_limit):
    with closing(ledger(path)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        count, used = db.execute(
            "SELECT COUNT(*), COALESCE(SUM(MAX(maximum, COALESCE(actual, 0))), 0) FROM dispatch WHERE model=?",
            (model,)).fetchone()
        total_count, total_used = db.execute(
            "SELECT COUNT(*), COALESCE(SUM(MAX(maximum, COALESCE(actual, 0))), 0) FROM dispatch").fetchone()
        if count >= per_model_limit or total_count >= total_limit or used + maximum > cap or total_used + maximum > total_cap:
            raise ProviderError("budget_or_request_limit")
        try:
            db.execute("INSERT INTO dispatch VALUES (?, ?, ?, ?, NULL)", (model, track, number, maximum))
        except sqlite3.IntegrityError:
            raise ProviderError("already_dispatched_reconcile_only") from None


def settle(path, model, track, number, actual):
    if actual is None:
        return
    with closing(ledger(path)) as db, db:
        db.execute("UPDATE dispatch SET actual=? WHERE model=? AND track=? AND round=?",
                   (actual, model, track, number))


def estimated_cost(spec, usage):
    adapter = spec["adapter"]
    if adapter == "wavespeed":
        return 20_000 if spec["settings"]["resolution"] == "1k" else 32_000
    if adapter == "openai" and usage:
        input_details = usage.get("input_tokens_details", {})
        output = usage.get("output_tokens")
        if output is not None and usage.get("input_tokens") is not None:
            if all(name in input_details for name in ("text_tokens", "image_tokens")):
                return input_details["text_tokens"] * 5 + input_details["image_tokens"] * 8 + output * 30
            return usage["input_tokens"] * 8 + output * 30
    if adapter == "gemini" and usage:
        def modality(field, label):
            return sum(row.get("token_count", 0) for row in usage.get(field, []) if row.get("modality") == label)
        tokens = usage.get("prompt_token_count", 0) + usage.get("candidates_token_count", 0)
        output_image = modality("candidates_tokens_details", "IMAGE")
        if output_image:
            return (tokens - output_image + 1) // 2 + output_image * 60
    return None


def image_details(path):
    with Image.open(path) as image:
        return image.format, image.size


def provider_preflight(spec, rounds, *, google_free=False, openai_credit=False):
    key = credential(spec["credential"])
    if not key:
        raise ProviderError("credential_unavailable")
    adapter = spec["adapter"]
    if adapter == "wavespeed":
        balance = balance_wavespeed(key)
        if balance * 1_000_000 < len(rounds) * spec["reserve_micro_usd"]:
            raise ProviderError("insufficient_existing_credits")
    if adapter == "gemini" and (not google_free or spec["settings"].get("free_only") is not True):
        raise ProviderError("requires_verified_unbilled_express_account")
    if adapter == "openai":
        if not openai_credit:
            raise ProviderError("requires_verified_prepaid_credit_and_autoreload_off")
        access_openai(spec["model"], key)
    return key


def persist_generation(store, spec, number, generation, elapsed, ledger_path):
    estimate = estimated_cost(spec, generation.usage)
    store.save_output(number, generation.image, model_version=generation.version,
                      duration=round(elapsed, 3), usage=generation.usage,
                      estimated_cost={"usd": None if estimate is None else estimate / 1_000_000,
                                      "basis": "published_estimate",
                                      "credit_debit_usd": 0 if spec["adapter"] == "gemini" else None})
    debit = 0 if spec["adapter"] == "gemini" else estimate
    settle(ledger_path, spec["slug"], store.kind, number, debit)
    print(f'{spec["name"]} | round {number:03d} | archived native image | {elapsed:.2f} s', flush=True)
    if debit is not None and debit > spec["reserve_micro_usd"]:
        raise ProviderError("estimate_exceeded_reserved_cost")


def archive_root(version):
    return RUNS / version


def run_model(spec, version, track, rows, root, *, pilot_live=False, google_free=False, openai_credit=False,
              authorization=None):
    """Dispatch only pending work, using a separate immutable reservation per request."""
    slug = spec["slug"]
    store = RoundStore(root, TRACKS[track], slug)
    original_hash = verify_original()["sha256"]
    states = store.verify_chain(original_hash)
    if len(states) > len(rows):
        raise ProviderError("archive_longer_than_protocol")
    for number, state in enumerate(states, 1):
        intent = read_json(store.path_for(number) / "intent.json")
        row = rows[number - 1]
        if (intent.get("protocol_sha256") != document_hash(rows)
                or intent.get("registry_sha256") != document_hash(spec)
                or intent["prompt"] != row["prompt"] or intent["input_round"] != row["input_round"]):
            raise ProviderError("archived_run_configuration_changed")
        if state != "complete":
            raise ProviderError("unresolved_round_resume_only")
    if len(states) == len(rows):
        print(f'{spec["name"]} | {len(rows)} existing rounds verified | zero new requests', flush=True)
        return
    if pilot_live:
        if version != PILOT or PILOT_MODELS.get(slug) != document_hash(spec):
            raise ProviderError("model_or_settings_outside_pilot_authorization")
        maximum, cap = spec["reserve_micro_usd"], spec["cap_micro_usd"]
        grant = {"maximum": maximum, "cap": cap, "total_cap": PILOT_TOTAL_CAP,
                 "per_model_limit": 3, "total_limit": 9}
    else:
        if authorization is None:
            raise ProviderError("formal_run_has_no_approved_budget")
        grant = authorization
    key = provider_preflight(spec, rows[len(states):], google_free=google_free, openai_credit=openai_credit)
    print(f'{spec["name"]} | selected {spec["model"]} | read-only preflight passed', flush=True)
    ledger_path = root / "budget.sqlite3"
    for row in rows[len(states):]:
        number, parent = row["round"], row["input_round"]
        source = ORIGINAL if parent == 0 else store.path_for(parent) / store.completed(parent)["output"]
        fmt, size = image_details(source)
        if fmt not in MIME:
            raise ProviderError("provider_cannot_reuse_native_input")
        if pilot_live and spec["adapter"] == "openai" and (size[0] > 720 or size[1] > 1280):
            raise ProviderError("input_dimensions_outside_cost_preflight")
        data = source.read_bytes()
        reserve_budget(ledger_path, slug, store.kind, number, **grant)
        store.reserve(number, exact_model=spec["model"], prompt=row["prompt"], input_bytes=data,
                      predecessor=parent, options={**spec["settings"], "edited_regions": row["allowed_edit_regions"]},
                      context={"provider": spec["provider"], "version": version, "run_id": root.name,
                               "protocol_sha256": document_hash(rows), "registry_sha256": document_hash(spec)})
        print(f'{spec["name"]} | round {number:03d} | budget reserved | {row["prompt"]}', flush=True)
        started = time.perf_counter()
        try:
            generation = ADAPTERS[spec["adapter"]](spec, key, data, fmt, row["prompt"],
                                                  lambda job: store.record_provider_job(number, job))
        except Exception as exc:
            save_json(store.path_for(number) / "stop.json", {
                "timestamp_utc": utc_now(), "status": safe_failure(exc),
                "duration_until_error_seconds": round(time.perf_counter() - started, 3),
                "automatic_resubmission": False,
            })
            raise
        persist_generation(store, spec, number, generation, time.perf_counter() - started, ledger_path)


def resume_poll(spec, version, track, root):
    store = RoundStore(root, TRACKS[track], spec["slug"])
    states = store.verify_chain(verify_original()["sha256"])
    if not states or states[-1] == "complete":
        return "No unresolved archived request."
    number = len(states)
    job_path = store.path_for(number) / "provider_job.json"
    if spec["adapter"] != "wavespeed" or not job_path.is_file():
        return "Reconcile the unresolved request with the provider. Zero generation requests sent."
    intent = read_json(store.path_for(number) / "intent.json")
    if intent.get("registry_sha256") != document_hash(spec):
        raise ProviderError("archived_run_configuration_changed")
    key = credential(spec["credential"])
    if not key:
        raise ProviderError("credential_unavailable")
    job = read_json(job_path)["provider_job_id"]
    generation = wavespeed_result(key, job)
    persist_generation(store, spec, number, generation, intent_elapsed(intent), root / "budget.sqlite3")
    return "Recovered the existing prediction. Zero generation requests sent."


def intent_elapsed(intent):
    from datetime import datetime, timezone

    return max(0, (datetime.now(timezone.utc) - datetime.fromisoformat(intent["timestamp_utc"])).total_seconds())


def import_publication(public, root, track):
    """Verify and load a portable per-model archive. No provider calls or writes to Git files."""
    manifest_path = public / "manifest.json"
    if not manifest_path.is_file():
        return
    manifest = read_json(manifest_path)
    original_hash = verify_original()["sha256"]
    if manifest["fixture_sha256"] != original_hash:
        raise ValueError("Publication manifest uses a different original.")
    version = manifest.get("version")
    rows = protocol_rows(version, track) if version is not None else None
    if rows is not None and document_hash(rows) != manifest.get("protocol_rows_sha256"):
        raise ValueError("Publication manifest uses a different protocol.")
    for slug, numbers in manifest["models"].items():
        store = RoundStore(root, TRACKS[track], slug)
        states = store.verify_chain(original_hash)
        for number in numbers:
            directory = public / slug
            packet = read_json(directory / f"round-{number:03}.json")
            record = packet["generation"]
            filename = record["output"]
            if (filename != f"round-{number:03}{Path(filename).suffix}"
                    or Path(filename).suffix not in FORMATS.values()):
                raise ValueError("Unexpected file name in archive manifest.")
            path = directory / filename
            pixels = path.read_bytes()
            with Image.open(path) as im:
                if list(im.size) != record["dimensions"] or FORMATS[im.format] != path.suffix:
                    raise ValueError("Published output dimensions or format disagree with metadata.")
                im.verify()
            if (sha256(pixels) != record["output_sha256"] or record["model"] != slug
                    or record["round"] != number or record["experiment_type"] != store.kind):
                raise ValueError("Published round failed integrity validation.")
            parent = record["input_round"]
            if rows is not None and (record["version"] != version or record["prompt"] != rows[number - 1]["prompt"]
                                     or parent != rows[number - 1]["input_round"]):
                raise ValueError("Published round disagrees with the versioned prompt or dependency.")
            expected = original_hash if parent == 0 else store.completed(parent)["output_sha256"]
            if record["input_sha256"] != expected or not 0 <= parent < number:
                raise ValueError("Published input lineage is broken.")
            if number <= len(states):
                if states[number - 1] != "complete" or store.completed(number) != record:
                    raise ValueError("Existing round disagrees with the public archive.")
                continue
            if number != len(states) + 1:
                raise ValueError("Published archive has missing rounds.")
            folder = store.path_for(number)
            folder.mkdir(parents=True, exist_ok=False)
            derived = {"output", "output_sha256", "dimensions", "model_version", "generation_duration_seconds",
                       "saved_at_utc", "usage", "estimated_cost"}
            save_json(folder / "intent.json", {k: v for k, v in record.items() if k not in derived})
            immutable_write(folder / filename, pixels)
            save_json(folder / "result.json", record)
            store.save_evaluation(number, packet["automatic"])
            store.save_review(number, packet["human_review"])
            states.append("complete")
        store.verify_chain(original_hash)


def evaluate_model(spec, version, track, root, out):
    """Recalculate metrics from saved bytes without reading API keys."""
    store = RoundStore(root, TRACKS[track], spec["slug"])
    truth = ground_truth()
    states = store.verify_chain(verify_original()["sha256"])
    reference = Image.open(ORIGINAL).convert("RGB")
    config_path = ROOT / "protocols" / version / "scoring.json"
    config = read_json(config_path) if config_path.is_file() else None
    scoring = config["automation"] if config is not None else {}
    rows = []
    for number, state in enumerate(states, 1):
        if state != "complete":
            continue
        folder = store.path_for(number)
        record = store.completed(number)
        with Image.open(folder / record["output"]) as image:
            automatic, _, _ = evaluate(reference, image, truth, record["options"]["edited_regions"], scoring=scoring)
            candidate, _ = normalize_image(image, reference.size)
        parent = record["input_round"]
        previous = reference
        if parent:
            prior_record = store.completed(parent)
            with Image.open(store.path_for(parent) / prior_record["output"]) as prior:
                previous, _ = normalize_image(prior, reference.size)
        drift, _, _ = visual_metrics(previous, candidate, truth, record["options"]["edited_regions"],
                                     rgb_threshold=scoring.get("changed_rgb_threshold", 8))
        automatic["versus_input"] = {"input_round": parent, "protected": drift["protected"]}
        automatic["scoring_sha256"] = document_hash(config) if config is not None else None
        if not (folder / "evaluation.json").exists():
            store.save_evaluation(number, automatic)
        review_path = folder / "human-review.json"
        review = read_json(review_path) if review_path.is_file() else {"status": "pending"}
        rows.append({"generation": record, "automatic": automatic, "human_review": review})
    path = out / spec["slug"] / "metrics.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return rows


def safe_failure(exc):
    if isinstance(exc, ProviderError) and re.fullmatch(r"[a-z_0-9]+", str(exc)):
        return str(exc)
    return type(exc).__name__
