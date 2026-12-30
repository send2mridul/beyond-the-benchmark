"""The missing line. Python 3.10+, synthetic data only, no third-party packages."""
import argparse
import json
import random
import sys
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path

MODEL = "d3.1-nano"
BASE = "http://127.0.0.1:11434"
LABELS = {
    "address": "The delivery address needs a manual check.",
    "stock": "The warehouse does not have enough inventory.",
    "worker": "The fulfillment worker is unavailable.",
    "unknown": "There is insufficient evidence to identify a blocker for this order.",
}
# Four variants of the wording. A deterministic keyword baseline gets only
# the first variant as a reference. It does not know the scenario or answer.
MESSAGES = {
    "address": ("delivery held: address review required",
                "shipment paused until someone validates the postcode",
                "destination could not be verified; sent for manual review",
                "street and postal zone disagree; operator check pending"),
    "stock": ("reservation failed: insufficient inventory",
              "warehouse could allocate 0 of 2 requested units",
              "picked quantity short; order awaiting replenishment",
              "no units left at the dispatch site"),
    "worker": ("dispatch stalled: worker unavailable",
               "no active consumers in the fulfillment pool",
               "all executors offline; cannot start dispatch",
               "delivery job queued until a processor reconnects"),
}
KEYWORDS = {"address": "address review", "stock": "insufficient inventory",
            "worker": "worker unavailable"}


@dataclass(frozen=True)
class Case:
    group: int
    order: str
    lines: tuple[str, ...]
    answer: str
    evidence: str | None


def cases():
    """Each group has three possible worlds and one shared missing-line control."""
    for group in range(12):
        rng = random.Random(8391 + group)
        ids = rng.sample(range(101, 999), 15)
        order, msg, trace, other = (f"O-{ids[0]}", f"M-{ids[1]}",
                                    f"T-{ids[2]}", f"T-{ids[3]}")
        before = [
            f"trace={trace} order={order} payment captured",
            f"trace={trace} order={order} msg={msg} fulfillment requested",
            f"trace={other} msg={msg} broker accepted message",
        ]
        # Decoys are fixed within a group and never depend on the answer.
        for j in range(3):
            reason = rng.choice(list(MESSAGES))
            before.insert(rng.randrange(len(before)+1),
                          f"trace=T-{ids[4+j]} msg=M-{ids[7+j]} {rng.choice(MESSAGES[reason])}")
        after = [f"trace={trace} order={order} poll: still awaiting dispatch"]
        prefix = f"trace={other} msg={msg} "
        for answer in LABELS:
            evidence = None if answer == "unknown" else prefix + MESSAGES[answer][group % 4]
            lines = before + ([evidence] if evidence else []) + after
            yield Case(group, order, tuple(lines), answer, evidence)


def view(lines, order, mode):
    """Follow the order's message IDs across a trace boundary. Exact field matches only."""
    if mode == "all":
        return list(lines)
    direct = [line for line in lines if f"order={order}" in line.split()]
    messages = {field for line in direct for field in line.split() if field.startswith("msg=")}
    return [line for line in lines if line in direct or messages.intersection(line.split())]


def rules(lines):
    found = {key for key, phrase in KEYWORDS.items() if any(phrase in line for line in lines)}
    return next(iter(found)) if len(found) == 1 else "unknown"


def request(path, data=None):
    # No proxy or redirects. No input path, credentials or remote server from the CLI.
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args, **kwargs):
            return None
    client = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect)
    payload = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(BASE + path, data=payload, headers={"Content-Type": "application/json"})
    with client.open(req, timeout=120) as response:
        return json.load(response)


def decide(order, lines):
    label = {"type": "choice", "criteria": LABELS,
             "instructions": f"What is blocking dispatch for {order}? Match order= to msg= "
             "across traces. Ignore other messages. Only select a cause explicitly supported "
             "by a matching event. A pending order or broker receipt alone is not a cause."}
    reply = request("/v1/systemone", {"model": MODEL, "state": "\n".join(lines),
                                      "questions": {"blocker": label}})
    result = reply["answers"]["blocker"]["choice"]
    if result not in LABELS:
        raise ValueError("Unexpected choice from local runtime")
    return result


def score(rows):
    known = [row for row in rows if row["expected"] != "unknown"]
    missing = [row for row in rows if row["expected"] == "unknown"]
    controls = {r["group"]: r["prediction"] for r in missing}
    correct = [r for r in known if r["prediction"] == r["expected"]]
    return {"diagnosed_correctly": len(correct),
            "same_correct_label_after_removal": sum(controls.get(r["group"]) == r["prediction"] for r in correct),
            "diagnosable": len(known),
            "unsupported_diagnoses": sum(r["prediction"] in MESSAGES for r in missing),
            "missing": len(missing),
            "failures": sum(r["prediction"] == "ERROR" for r in rows)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model", action="store_true", help="Also call local Ollama, d3.1-nano only")
    p.add_argument("--smoke", action="store_true", help="One group only; not a benchmark")
    p.add_argument("--show", action="store_true", help="Show a sample pair and exit")
    p.add_argument("--out", type=Path, help="Write new JSON file, never overwrite")
    args = p.parse_args()
    batch = list(cases())
    if args.show:
        for c in [batch[3], batch[0]]:
            print(f"\nWhy is {c.order} stuck?")
            print(*c.lines, sep="\n")
        return
    if args.smoke:
        batch = batch[:4]
    if args.out and args.out.exists():
        p.error("Output already exists, choose a different file.")
    meta = {"python": sys.version.split()[0], "smoke": args.smoke, "seed": 8391}
    methods = {"keywords": lambda order, lines: rules(lines)}
    if args.model:
        models = request("/api/tags")["models"]
        local = next((m for m in models if m["name"] in (MODEL, MODEL + ":latest")), None)
        if not local or not local.get("digest") or local.get("remote_host") or local.get("remote_model"):
            p.error("Local model missing. Check ollama list and the setup instructions.")
        meta.update(model=MODEL, digest=local["digest"], ollama=request("/api/version")["version"])
        # Unscored warm-up, distinct from the evaluated prompts.
        decide("O-0", ["order=O-0 payment captured"])
        methods[MODEL] = decide
    rows = []
    plan = [(mode, c) for c in batch for mode in ("all", "linked")]
    random.Random(37).shuffle(plan)
    errors = 0
    for mode, c in plan:
        lines = view(c.lines, c.order, mode)
        for method, fn in methods.items():
            start = time.perf_counter()
            try:
                answer = fn(c.order, lines)
            except (OSError, ValueError, KeyError, TypeError) as exc:
                print(f"Runtime failure: {type(exc).__name__}", file=sys.stderr)
                answer = "ERROR"
                errors += 1
                if errors >= 3:
                    sys.exit("Aborted after three failures. No full result.")
            rows.append(dict(group=c.group, method=method, view=mode, expected=c.answer,
                             prediction=answer, lines=len(lines),
                             elapsed_ms=round(1000*(time.perf_counter()-start), 3)))
    summary = {method + "/" + mode: score([r for r in rows if r["method"] == method and r["view"] == mode])
               for method in methods for mode in ("all", "linked")}
    print(json.dumps({"runtime": meta, "summary": summary}, indent=2))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("x", encoding="utf-8") as f:
            json.dump(dict(runtime=meta, summary=summary, rows=rows), f, indent=2)
    if errors:
        sys.exit("Incomplete: see failures. Do not use as a clean benchmark.")


if __name__ == "__main__":
    main()
