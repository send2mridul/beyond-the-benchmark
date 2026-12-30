"""001-F1: compare two prompts on the same new, message-linked fixtures."""
import argparse
import json
import random
import time
from pathlib import Path

import incident


CLARIFICATION = (" If matching events support different causes and leave the conflict unresolved, "
                 "select unknown regardless of report order.")
ARMS = ("original", "explicit")
CONDITIONS = ("clean", "missing", "conflict")
SEED = 163
# Fresh wordings and identifiers. Each cause has two clean cases; each pair of
# causes appears twice in conflicts, once in each order.
REPORTS = (
    ("address", "shipment blocked until logistics approves the recipient address"),
    ("stock", "allocation rejected because the requested item is sold out"),
    ("worker", "cannot dispatch because every fulfillment worker is down"),
    ("address", "dispatch on hold until a person checks the delivery address"),
    ("worker", "no operating fulfillment workers can take the dispatch job"),
    ("stock", "shipment held because no sellable units are available"),
)
CONFLICTS = ((0, 1), (1, 2), (2, 0), (5, 3), (4, 5), (3, 4))


def cases():
    for group, (cause, report) in enumerate(REPORTS):
        order, message, producer, consumer = [f"{prefix}-{8200 + 4 * group + i}"
                                              for i, prefix in enumerate(("O", "M", "T", "T"))]
        outcomes = (report, "receipt confirmed by consumer"), (
            "receipt confirmed by consumer", "queue entry checked by consumer"), tuple(
            REPORTS[index][1] for index in CONFLICTS[group])
        for condition, observations in zip(CONDITIONS, outcomes):
            lines = [f"trace={producer} order={order} payment captured",
                     f"trace={producer} order={order} msg={message} fulfillment requested",
                     *(f"trace={consumer} msg={message} {text}" for text in observations),
                     f"trace={producer} order={order} poll: still awaiting dispatch"]
            yield dict(group=group, condition=condition, expected=cause if condition == "clean" else "unknown",
                       order=order, lines=lines)


def payload(case, arm):
    instructions = (f"What is blocking dispatch for {case['order']}? Match order= to msg= "
                    "across traces. Ignore other messages. Only select a cause explicitly supported "
                    "by a matching event. A pending order or broker receipt alone is not a cause.")
    blocker = {"type": "choice", "criteria": incident.LABELS,
               "instructions": instructions + (CLARIFICATION if arm == "explicit" else "")}
    return {"model": incident.MODEL, "state": "\n".join(case["lines"]), "questions": {"blocker": blocker}}


def run(batch):
    random.Random(SEED).shuffle(batch)
    rows, errors = [], 0
    for i, case in enumerate(batch):
        for arm in ARMS if i % 2 == 0 else ARMS[::-1]:
            row = {key: case[key] for key in ("group", "condition", "expected")}
            row["prompt"] = arm
            start = time.perf_counter()
            try:
                response = incident.request("/v1/systemone", payload(case, arm))
                prediction = response["answers"]["blocker"]["choice"]
                if prediction not in incident.LABELS:
                    raise ValueError("Unexpected choice")
                row["prediction"] = prediction
            except (OSError, ValueError, KeyError, TypeError) as error:
                row.update(prediction="ERROR", error=type(error).__name__)
                errors += 1
            row["elapsed_ms"] = round((time.perf_counter() - start) * 1000, 3)
            rows.append(row)
            if errors == 3:
                return rows, errors
    return rows, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true", help="One group only")
    parser.add_argument("--out", type=Path, required=True, help="New JSON output path")
    args = parser.parse_args()
    if args.out.exists():
        parser.error("choose a new output path")
    models = incident.request("/api/tags")["models"]
    model = next((m for m in models if m["name"] in (incident.MODEL, incident.MODEL + ":latest")), {})
    if not model.get("digest") or model.get("remote_host") or model.get("remote_model"):
        parser.error("a local D3.1 Nano model is required")
    runtime = {"digest": model["digest"], "ollama": incident.request("/api/version")["version"],
               "model": incident.MODEL, "smoke": args.smoke, "seed": SEED}
    incident.decide("O-0", ["order=O-0 payment captured"])
    batch = list(cases())
    rows, errors = run(batch[:3] if args.smoke else batch)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x", encoding="utf-8") as output:
        json.dump(dict(runtime=runtime, rows=rows), output, indent=2)
    print(f"001-F1: {len(rows)} scored requests, {errors} errors. Saved {args.out}")
    return int(errors != 0)


if __name__ == "__main__":
    raise SystemExit(main())
