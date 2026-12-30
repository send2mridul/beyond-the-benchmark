"""Experiment 001 follow-up with a neutral replacement and conflicting reports."""
import argparse
import json
import random
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import incident


DECOY_SEED = 4817
EVALUATION_SEED = 37
UNSEEN = {
    "address": "consignment on hold until the shipping address is validated",
    "stock": "warehouse has zero allocatable pieces for this shipment",
    "worker": "dispatch deferred because no handler is accepting jobs",
}
# General symptom cues. Exact message IDs scope the search before matching.
CUES = {
    "address": ("address review", "postcode", "postal zone", "shipping address", "destination could not be verified"),
    "stock": ("insufficient inventory", "could allocate 0", "quantity short", "no units left", "out of stock"),
    "worker": ("worker unavailable", "no active consumers", "executors offline", "processor reconnects", "no handler"),
}
RUNTIME_ERRORS = (OSError, ValueError, KeyError, TypeError)


@dataclass(frozen=True)
class FollowupCase:
    group: int
    order: str
    lines: tuple[str, ...]
    expected: str
    condition: str
    wording: str


def cases():
    causes = tuple(UNSEEN)
    for control in incident.cases():
        if control.answer != "unknown":
            continue
        group, order = control.group, control.order
        linked = incident.view(control.lines, order, "linked")
        prefix = linked[2].removesuffix("broker accepted message")
        distractors = [line for line in control.lines if line not in linked]
        rng = random.Random(DECOY_SEED + group)
        rng.shuffle(distractors)
        # Place three unrelated rows among five linked rows. Keep positions and
        # IDs identical across the alternatives within a group.
        decoy_slots = set(rng.sample(range(8), len(distractors)))
        wording = "unseen" if group % 2 else "original"
        evidence = UNSEEN if wording == "unseen" else {
            cause: incident.MESSAGES[cause][(group // 2) % 4] for cause in causes
        }
        variants = [(cause, "clean", wording, [linked[2], prefix + message])
                    for cause, message in evidence.items()]

        # The conflict replaces the receipt with a second simultaneous report,
        # leaving line counts unchanged. There is no precedence or resolution.
        first, second = (causes[(group + offset) % len(causes)] for offset in (0, 1))
        conflict = [prefix + "parallel report: " + incident.MESSAGES[cause][0] for cause in (first, second)]
        variants.extend([
            ("unknown", "missing", "control", [linked[2], prefix + "correlation checkpoint recorded"]),
            ("unknown", "conflict", "control", conflict),
        ])
        for expected, condition, phrasing, reports in variants:
            connected = iter([*linked[:2], *reports, linked[3]])
            unrelated = iter(distractors)
            lines = tuple(next(unrelated if slot in decoy_slots else connected) for slot in range(8))
            yield FollowupCase(group, order, lines, expected, condition, phrasing)


def correlated_rules(order, lines):
    linked = incident.view(lines, order, "linked")
    found = {cause for cause, cues in CUES.items()
             if any(cue in line.lower() for cue in cues for line in linked)}
    return next(iter(found)) if len(found) == 1 else "unknown"


def summarize(rows):
    summary = {}
    conditions = ("clean", "missing", "conflict")
    for method, mode in sorted({(r["method"], r["view"]) for r in rows}):
        subset = [r for r in rows if (r["method"], r["view"]) == (method, mode)]
        summary[f"{method}/{mode}"] = {}
        for condition in conditions:
            group = [r for r in subset if r["condition"] == condition]
            summary[f"{method}/{mode}"][condition] = {
                "correct": sum(r["prediction"] == r["expected"] for r in group),
                "total": len(group),
                "unsupported": sum(r["expected"] == "unknown" and r["prediction"] in UNSEEN for r in group),
                "failures": sum(r["prediction"] == "ERROR" for r in group),
            }
    return summary


def warm_up(runtime):
    runtime["ollama"] = incident.request("/api/version")["version"]
    entries = incident.request("/api/tags")["models"]
    model = next((m for m in entries if m["name"] in (incident.MODEL, incident.MODEL + ":latest")), {})
    if not model.get("digest") or model.get("remote_host") or model.get("remote_model"):
        raise ValueError("Local d3.1-nano is required")
    runtime.update(model=incident.MODEL, digest=model["digest"])
    start = time.perf_counter()
    incident.decide("O-0", ["order=O-0 payment captured"])
    runtime["warmup_ms"] = round(1000 * (time.perf_counter() - start), 3)


def record_placement(runtime):
    try:
        models = incident.request("/api/ps")["models"]
        model = next((entry for entry in models if entry.get("digest") == runtime["digest"]), {})
        size, vram = model.get("size"), model.get("size_vram")
        placement = "unverified"
        if isinstance(size, int) and size > 0 and isinstance(vram, int):
            placement = "CPU" if vram == 0 else ("GPU" if vram >= size else "CPU/GPU")
        runtime.setdefault("placement", []).append({"reported": placement, "size": size, "size_vram": vram})
    except RUNTIME_ERRORS as exc:
        runtime.setdefault("placement", []).append({"reported": "unverified", "error": type(exc).__name__})


def evaluate(batch, methods, runtime):
    plan = [(mode, case) for case in batch for mode in ("all", "linked")]
    random.Random(EVALUATION_SEED).shuffle(plan)
    rows, failures = [], 0
    placement_checked = False
    for mode, case in plan:
        lines = incident.view(case.lines, case.order, mode)
        for method, classify in methods.items():
            row = dict(group=case.group, method=method, view=mode, expected=case.expected,
                       condition=case.condition, wording=case.wording, lines=len(lines),
                       input_bytes=len("\n".join(lines).encode("utf-8")))
            start = time.perf_counter()
            try:
                row["prediction"] = classify(case.order, lines)
            except RUNTIME_ERRORS as exc:
                row.update(prediction="ERROR", error=type(exc).__name__)
                failures += 1
            row["elapsed_ms"] = round(1000 * (time.perf_counter() - start), 3)
            rows.append(row)
            if method == incident.MODEL and row["prediction"] != "ERROR" and not placement_checked:
                record_placement(runtime)
                placement_checked = True
            if failures >= 3:
                return rows, "aborted after three errors"
    return rows, "finished with errors" if failures else "complete"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", action="store_true", help="Also call the local System One model")
    parser.add_argument("--smoke", action="store_true", help="One group only")
    parser.add_argument("--out", type=Path, required=True, help="Write a new JSON file")
    args = parser.parse_args()
    if args.out.exists():
        parser.error("output already exists; choose a new filename")

    batch = list(cases())
    if args.smoke:
        batch = batch[:5]
    methods = {"keywords": lambda order, lines: incident.rules(lines),
               "correlated_rules": correlated_rules, "always_unknown": lambda order, lines: "unknown"}
    if args.model:
        methods[incident.MODEL] = incident.decide
    runtime = dict(python=sys.version.split()[0], fixture_seed=8391, decoy_seed=DECOY_SEED,
                   evaluation_seed=EVALUATION_SEED, smoke=args.smoke,
                   planned_rows=len(batch) * 2 * len(methods))
    rows = []
    try:
        if args.model:
            warm_up(runtime)
    except RUNTIME_ERRORS as exc:
        runtime["error"] = type(exc).__name__
        status = "local model setup failed"
    else:
        rows, status = evaluate(batch, methods, runtime)
        if args.model and runtime.get("placement"):
            record_placement(runtime)
    result = dict(runtime=runtime, status=status, summary=summarize(rows))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x", encoding="utf-8") as file:
        json.dump(dict(result, rows=rows), file, indent=2)
    print(json.dumps(result, indent=2))
    return int(status != "complete")


if __name__ == "__main__":
    sys.exit(main())
