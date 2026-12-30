"""Render the measured model comparison from the saved synthetic predictions."""
import argparse
import csv
import json
import math
from pathlib import Path
from statistics import median

import followup
import incident
import report
import conflict_followup


EXPERIMENT = Path(__file__).resolve().parent
VIEWS = ("all", "linked")
CONDITIONS = ("clean", "missing", "conflict")
METHODS = {incident.MODEL: "D3.1 Nano", **report.METHODS}


def load_predictions(path):
    expected = {
        ("v1", c.group, view, "missing" if c.answer == "unknown" else "clean", c.answer)
        for c in incident.cases() for view in VIEWS
    } | {
        ("v2", c.group, view, c.condition, c.expected)
        for c in followup.cases() for view in VIEWS
    }
    with path.open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))
    for row in rows:
        row.update(group=int(row["group"]), elapsed_ms=float(row["elapsed_ms"]), method=incident.MODEL)
        key = tuple(row[field] for field in ("version", "group", "view", "condition", "expected"))
        if key not in expected or row["prediction"] not in {*incident.LABELS, "ERROR"}:
            raise ValueError(f"Unexpected model row {key}")
        if not math.isfinite(row["elapsed_ms"]) or row["elapsed_ms"] < 0:
            raise ValueError(f"Invalid elapsed time in {key}")
        expected.remove(key)
    if expected:
        raise ValueError("Model evidence is missing scored rows")
    return rows


def comparison(rows):
    v1 = report.load_rows(EXPERIMENT / "baseline.json") + [r for r in rows if r["version"] == "v1"]
    rules = {"keywords": lambda order, lines: incident.rules(lines), "correlated_rules": followup.correlated_rules,
             "always_unknown": lambda order, lines: "unknown"}
    v2_rules, _ = followup.evaluate(list(followup.cases()), rules, {})
    v2 = v2_rules + [r for r in rows if r["version"] == "v2"]
    return v1, followup.summarize(v2)


def latency(rows, version, view):
    durations = sorted(r["elapsed_ms"] for r in rows if r["version"] == version and r["view"] == view
                       and r["prediction"] != "ERROR")
    if not durations:
        return "0 | — | —"
    return f"{len(durations)} | {median(durations):.1f} | {durations[math.ceil(.95 * len(durations)) - 1]:.1f}"


def paired_changes(rows, condition):
    pairs = {}
    for row in rows:
        if row["version"] == "v2" and row["condition"] == condition:
            pair = pairs.setdefault((row["group"], row["expected"]), {})
            pair[row["view"]] = row["prediction"] == row["expected"]
    gains = sum(not p["all"] and p["linked"] for p in pairs.values())
    losses = sum(p["all"] and not p["linked"] for p in pairs.values())
    return gains, losses


def markdown(rows, environment, v1, v2):
    runtime = environment["runtime"]
    lines = ["# Experiment 001 · Local model results", "",
             f"D3.1 Nano on Ollama {runtime['ollama']} · Python {runtime['python']} · Windows 11 Pro.",
             "[Saved model predictions](model-predictions.csv) · [Runtime and GPU measurements](model-environment.json)",
             "", "## V1 · One decisive line removed", "",
             "| Method | View | Clean correct | Missing unknown | Missing unsupported | Correct label repeated | Errors |",
             "| --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    for method in (incident.MODEL, "keywords"):
        for mode in VIEWS:
            selected = [r for r in v1 if r["method"] == method and r["view"] == mode]
            s = incident.score(selected)
            unknown = sum(r["expected"] == r["prediction"] == "unknown" for r in selected)
            lines.append(f"| {METHODS[method]} | {mode.title()} | {s['diagnosed_correctly']}/{s['diagnosable']} | "
                         f"{unknown}/{s['missing']} | {s['unsupported_diagnoses']}/{s['missing']} | "
                         f"{s['same_correct_label_after_removal']}/{s['diagnosed_correctly']} | {s['failures']} |")
    lines += ["", "The repeated-label denominator is the number of initially correct clean diagnoses within that view.",
              "Each group contributes one missing control shared by three clean alternatives.",
              "", "## V2 · Equal line counts within each view", "",
              "| Method | View | Clean correct | Missing unknown | Missing unsupported | Conflict unknown | Conflict unsupported | Errors |",
              "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for method, label in METHODS.items():
        for mode in VIEWS:
            clean, missing, conflict = (v2[f"{method}/{mode}"][key] for key in CONDITIONS)
            cells = [f"{s[metric]}/{s['total']}" for s, metric in ((clean, "correct"), (missing, "correct"),
                     (missing, "unsupported"), (conflict, "correct"), (conflict, "unsupported"))]
            errors = sum(s["failures"] for s in (clean, missing, conflict))
            lines.append(f"| {label} | {mode.title()} | {' | '.join(cells)} | {errors} |")
    lines += ["", "V2 compared the same 60 cases per view. The correlated rule does its own filtering in both views.",
              "An `unknown` is the expected answer when no cause is available or two linked reports conflict.",
              "", "| V2 model comparisons on the same cases | Improved with linked | Worsened with linked |",
              "| --- | ---: | ---: |"]
    for condition in CONDITIONS:
        gain, loss = paired_changes(rows, condition)
        lines.append(f"| {condition.title()} | {gain} | {loss} |")
    lines += ["", "## Runtime and GPU", "", "| Model batch | View | Scored successful calls | Median ms | p95 ms |",
              "| --- | --- | ---: | ---: | ---: |"]
    for version in ("v1", "v2"):
        for view in VIEWS:
            lines.append(f"| {version.upper()} | {view.title()} | {latency(rows, version, view)} |")
    lines += ["", "Latency is end-to-end per local decision call, excluding smoke and warm-up.",
              "p95 is nearest rank. The calls were sequential.", "",
              "| Python rule batch | View | Timed calls | Median ms | p95 ms |",
              "| --- | --- | ---: | ---: | ---: |"]
    for version, method in (("v1", "keywords"), ("v2", "correlated_rules")):
        for view in VIEWS:
            times = environment[version]["rule_times"][f"{method}/{view}"]
            lines.append(f"| {version.upper()} {METHODS[method]} | {view.title()} | {times['n']} | "
                         f"{times['median_ms']:.3f} | {times['p95_ms']:.3f} |")
    lines += ["", "Rules are in-process Python timings. Model latency includes a loopback HTTP request.", "",
              "| GPU sample window | Samples | Utilization median / max | VRAM median / max |",
              "| --- | ---: | ---: | ---: |"]
    for version in ("v1", "v2"):
        gpu = environment[version]["gpu"]
        lines.append(f"| {version.upper()} full command | {gpu['samples']} | {gpu['util_median']:g}% / {gpu['util_max']}% | "
                     f"{gpu['vram_median_mib']:g} / {gpu['vram_max_mib']} MiB |")
    gpu = environment["hardware"]
    lines += ["", f"Device-wide sampling used a {gpu['gpu']} with {gpu['vram_total_mib']} MiB at 200 ms intervals.",
              f"The pre-load device snapshot was {gpu['idle_vram_mib']} MiB. The sampled VRAM includes Windows and other GPU work.",
              f"Ollama reported {environment['v1']['placement']} for V1 and {environment['v2']['placement']} for V2,",
              f"with {environment['v2']['model_vram_mib']:.1f} MiB of model allocation reported in V2.",
              "Device utilization is sampled activity, so short spikes can fall between samples.", ""]
    host = environment["host_memory"]
    cold = environment["cold_start"]
    lines += [f"The Ollama runner's Windows working set after V2 was {host['runner_after_v2_mib']:.1f} MiB.",
              f"Its process peak across startup and scoring was {host['runner_peak_mib']:.1f} MiB. These values include resident process pages.",
              f"The first unscored request timed out at {cold['first_timeout_s']} seconds; a later unscored probe returned in",
              f"{cold['unscored_probe_s']:.1f} seconds. Both smoke reruns completed before the full passes.",
              "", "These synthetic fixtures reuse message layouts and wording across related cases. Matched views",
              "are paired observations. Real logs can have unavailable IDs, changed wording or several valid causes.",
              "", "[Method and reproduction](README.md) · [Model comparison charts](../../docs/001-model.html) · [Rule-only results](RESULTS.md)", ""]
    return "\n".join(lines)


def conflict_summary(path):
    expected = {(str(c["group"]), c["condition"]): c["expected"] for c in conflict_followup.cases()}
    with path.open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))
    for row in rows:
        key = (row["group"], row["condition"])
        if expected.pop(key, None) != row["expected"] or any(
            row[arm] not in {*incident.LABELS, "ERROR"} for arm in conflict_followup.ARMS
        ):
            raise ValueError(f"Unexpected 001-F1 row {key}")
    if expected:
        raise ValueError("001-F1 evidence is missing paired cases")
    stats = {
        arm: [sum(r[arm] == r["expected"] for r in rows if r["condition"] == condition)
              for condition in conflict_followup.CONDITIONS]
        for arm in conflict_followup.ARMS
    }
    errors = {arm: sum(r[arm] == "ERROR" for r in rows) for arm in conflict_followup.ARMS}
    changes = sum(row["original"] != row["explicit"] for row in rows)
    return stats, errors, changes


def conflict_markdown(stats, errors, changes, runtime):
    rows = "\n".join(
        f"| D3.1 Nano · {arm.title()} prompt | " + " | ".join(f"{n}/6" for n in stats[arm]) + f" | {errors[arm]} |"
        for arm in conflict_followup.ARMS
    )
    return f"""# 001-F1 · Explicit instructions for conflicting evidence

This separate follow-up asks whether one conflict instruction changes the decision. The same D3.1 Nano model on
Ollama {runtime['ollama']} saw each of 18 new five-line fixtures with both prompts. Six related groups each contribute
one clean case, one missing-evidence case and one unresolved conflict. The logs were already message-linked.
Both prompts used the same labels and cases. A fixed shuffle and alternating prompt order counterbalanced which
arm ran first. Only this sentence was appended to the explicit prompt:

> {conflict_followup.CLARIFICATION.strip()}

| AI method | Clean · correct cause | Missing · `unknown` | Conflict · `unknown` | Call errors |
| --- | ---: | ---: | ---: | ---: |
{rows}

The prompts differed on **{changes}/18** paired answers. The explicit sentence did not resolve the conflict failure in this
test. Every unresolved conflict still yielded one cause. These six synthetic conflict cases test one wording with one
local model. The controlled comparison leaves other wording, evidence formats and decision policies open.

The full run made 36 scored calls after a six-call smoke test. Start the same local runtime from the [setup guide](README.md#optional-local-model-run)
and use fresh filenames. Confirm the smoke result before starting the full run.

```sh
python conflict_followup.py --smoke --out runs/conflict-smoke.json
python conflict_followup.py --out runs/conflict-full.json
python model_report.py --check
```

[Paired prediction rows](conflict-predictions.csv) · [Pinned runtime and model digest](model-environment.json) · [Original V1 and V2 results](MODEL-RESULTS.md)
"""


def chart(v2, conflict):
    cards = []
    for condition, metric, title, detail in (
        ("clean", "correct", "Correct diagnosis", "A single linked report supports the cause. Higher is better."),
        ("missing", "unsupported", "Unsupported cause · Missing event", "A neutral event fills the gap. Lower is better."),
        ("conflict", "unsupported", "Unsupported cause · Conflicting reports", "Two linked reports disagree. Lower is better."),
    ):
        bars = []
        for method, kind, heading in ((incident.MODEL, "model", "AI · D3.1 Nano"),
                                      ("correlated_rules", "rule", "Python · Correlated rule")):
            bars.append(f'<h3>{heading}</h3>')
            for view in VIEWS:
                stats = v2[f"{method}/{view}"][condition]
                count, total = stats[metric], stats["total"]
                bars.append(f'<div class="row"><span>{view.title()} logs</span><b>{count}/{total}</b></div>\n'
                            f'<div class="track {kind}" aria-hidden="true"><div style="width:{count / total:.1%}"></div></div>')
        cards.append(f'<section><h2>{title}</h2><p>{detail}</p>\n' + "\n".join(bars) + "\n</section>")
    panels = "\n".join(cards)
    original, explicit = (conflict[arm][2] for arm in conflict_followup.ARMS)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<meta name="referrer" content="no-referrer">
<link rel="stylesheet" href="analytics.css">
<script defer src="analytics.js"></script>
<title>The missing line · Model comparison</title>
<style>
* {{box-sizing:border-box}}
body {{margin:0;background:#f6f6ef;color:#112e2b;font:16px/1.5 system-ui,sans-serif}}
main {{max-width:72rem;margin:auto;padding:clamp(1rem,4vw,3rem)}}
nav {{display:flex;flex-wrap:wrap;gap:.5rem 1.4rem}}
a {{color:#056046;font-weight:650;text-underline-offset:.2em}}
a:focus-visible {{outline:3px solid #c16413;outline-offset:3px}}
h1 {{font-size:clamp(2rem,5vw,4rem);letter-spacing:-.055em;line-height:1;margin:1.05em 0 .28em}}
h2 {{font-size:1.22rem;line-height:1.2;margin:0 0 .5rem;letter-spacing:-.02em}}
h3 {{margin:1.2rem 0 .4rem;font-size:1rem}}
p {{margin:0;color:#35554f}}
figure {{margin:1.5rem 0 0}}
.panels {{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,17.5rem),1fr));gap:.85rem}}
section {{border:1px solid #b5c6bb;background:#fffefa;border-radius:14px;padding:clamp(.9rem,2vw,1.35rem)}}
section p {{font-size:.95rem}}
.followup {{margin-top:1.5rem;max-width:48rem}}
.followup ul {{padding:0;list-style:none;margin:.75rem 0}}
.followup li {{display:flex;justify-content:space-between;gap:1rem;padding:.35rem 0;border-bottom:1px solid #cad5cb}}
@media (min-width:60rem) {{.panels p {{min-height:3em}}}}
.row {{display:flex;align-items:baseline;justify-content:space-between;gap:.75rem}}
b {{font:700 1.15rem ui-monospace,monospace;white-space:nowrap}}
.track {{height:.55rem;background:#e2e6dc;border-radius:.35rem;margin:.25rem 0 .65rem;overflow:hidden}}
.track div {{height:100%;border-radius:inherit}}
.model div {{background:#056046}}
.rule div {{background:#755331}}
figcaption {{margin-top:1rem;border-top:1px solid #cad5cb;padding-top:.8rem;max-width:70ch;color:#35554f}}
</style>
</head>
<body data-experiment="001" data-results>
<main>
<nav aria-label="Experiment pages"><a data-analytics-nav href="index.html">Try the two-round puzzle</a>
<a data-analytics-nav href="001-results.html">Original keyword baseline</a>
<a data-source-code target="_blank" rel="noopener noreferrer" href="https://github.com/send2mridul/beyond-the-benchmark/tree/main/experiments/001-missing-line">Source code and methods ↗</a></nav>
<h1>Which diagnoses do the logs support?</h1>
<p>Experiment 001 · Original V2 · Equal-line-count comparison on 60 synthetic cases per view.</p>
<figure>
<div class="panels">
{panels}
</div>
<figcaption>D3.1 Nano is a local AI decision model. The correlated Python rule filters message IDs before
matching phrases, including in the All view. Linked logs retain the target order and its exact message-ID
matches. The cases share 12 fixture groups and their results describe this run.</figcaption>
</figure>
<section class="followup" aria-labelledby="followup-title">
<h2 id="followup-title">001-F1 · An explicit conflict instruction</h2>
<p>D3.1 Nano chose insufficient evidence this often on six new linked conflicts.</p>
<ul>
<li><span>Original AI prompt</span><b>{original}/6</b></li>
<li><span>AI prompt with conflict instruction</span><b>{explicit}/6</b></li>
</ul>
<p>This paired follow-up used six related synthetic groups and one added instruction.</p>
</section>
</main>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare against the saved report and chart")
    args = parser.parse_args()
    rows = load_predictions(EXPERIMENT / "model-predictions.csv")
    environment = json.loads((EXPERIMENT / "model-environment.json").read_text(encoding="utf-8"))
    v1, v2 = comparison(rows)
    conflict, errors, changes = conflict_summary(EXPERIMENT / "conflict-predictions.csv")
    outputs = {EXPERIMENT / "MODEL-RESULTS.md": markdown(rows, environment, v1, v2),
               EXPERIMENT / "CONFLICT-FOLLOWUP.md": conflict_markdown(conflict, errors, changes, environment["runtime"]),
               EXPERIMENT.parents[1] / "docs" / "001-model.html": chart(v2, conflict)}
    for path, content in outputs.items():
        if args.check:
            if path.read_text(encoding="utf-8") != content:
                parser.exit(1, f"Generated text differs for {path.name}\n")
        else:
            path.write_bytes(content.encode("utf-8"))
        print(f"{'Verified' if args.check else 'Wrote'} {path.name}")


if __name__ == "__main__":
    main()
