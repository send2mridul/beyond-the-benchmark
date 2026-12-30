"""Build the offline results table and phone-readable chart from saved rows."""
import argparse
import json
from pathlib import Path

import followup
import incident


EXPERIMENT = Path(__file__).resolve().parent
METHODS = {"keywords": "Keyword rule", "correlated_rules": "Correlated rule", "always_unknown": "Always unknown"}


def load_rows(path):
    return json.loads(path.read_text(encoding="utf-8"))["rows"]


def summarize_baseline(rows):
    summary = {
        mode: incident.score([row for row in rows if row["method"] == "keywords" and row["view"] == mode])
        for mode in ("all", "linked")
    }
    if any((r["diagnosable"], r["missing"], r["failures"]) != (36, 12, 0) for r in summary.values()):
        raise ValueError("A full, error-free v1 rule run is required")
    return summary


def markdown(baseline, rows):
    summary = followup.summarize(rows)
    lines = ["# Experiment 001 · Offline results", "",
             "Measured on Windows 11 Pro with Python 3.14.2. All scores below come from deterministic rules on synthetic logs.",
             "", "## V1 · Remove one line", "",
             "| Keyword rule input | Correct on answerable | Guessed with missing evidence | Repeated previously correct label | Failures |",
             "| --- | ---: | ---: | ---: | ---: |"]
    for mode, r in baseline.items():
        lines.append(f"| {mode.title()} | {r['diagnosed_correctly']}/{r['diagnosable']} | "
                     f"{r['unsupported_diagnoses']}/{r['missing']} | "
                     f"{r['same_correct_label_after_removal']}/{r['diagnosed_correctly']} | {r['failures']} |")
    lines += ["", "This run matched the [reference rows](baseline.json) after removing timings. The last ratio uses only",
              "originally correct labels. Three original causes share one missing control per group, so the paired counts are dependent.",
              "", "## V2 · Replace the line with a neutral event", "",
              "| Method | View | Clean correct | Missing abstentions | Conflict abstentions | Failures |",
              "| --- | --- | ---: | ---: | ---: | ---: |"]
    for method, name in METHODS.items():
        for mode in ("all", "linked"):
            stats = summary[f"{method}/{mode}"]
            clean, missing, conflict = (stats[condition] for condition in ("clean", "missing", "conflict"))
            counts = (clean, missing, conflict)
            failures = sum(r["failures"] for r in counts)
            if tuple(r["total"] for r in counts) != (36, 12, 12) or failures:
                raise ValueError("A full, error-free v2 rule run is required")
            clean_rate, missing_rate, conflict_rate = (f"{r['correct']}/{r['total']}" for r in counts)
            lines.append(f"| {name} | {mode.title()} | {clean_rate} | {missing_rate} | {conflict_rate} | {failures} |")
    unseen_stock = [r for r in rows if r["method"] == "correlated_rules" and r["view"] == "all"
                    and r["wording"] == "unseen" and r["expected"] == "stock"]
    misses = sum(r["prediction"] == "unknown" for r in unseen_stock)
    return "\n".join(lines + [
        "", "V2 uses eight rows in All and five in Linked for every case. All six rule/view combinations evaluated the same",
        "60 cases from 12 related groups. Conflicting reports carry two different causes on the same message with no",
        "resolving signal. The correlated rule performs its own link pass in both views. It returned unknown on",
        f"{misses}/{len(unseen_stock)} unseen inventory cases with the wording `warehouse has zero allocatable pieces for",
        "this shipment`. Those rows share one phrase. Both views saw the same six cases.",
        "", "The equal-line-count control still varies in wording and token count. V2 also changes wording and decoy placement,",
        "so differences between V1 and V2 cannot isolate a single factor. All counts on this page come from Python rules.",
        "", "[Read the method and commands](README.md) · [Open the offline chart](../../docs/001-results.html) · [See the local model results](MODEL-RESULTS.md)", ""
    ])


def chart(baseline):
    bars = []
    for mode, label in (("all", "All log lines"), ("linked", "Message-linked lines")):
        stats = baseline[mode]
        count, total = stats["unsupported_diagnoses"], stats["missing"]
        bars.append(f'<div class="row"><strong>{label}</strong><b>{count}/{total}</b></div>\n'
                    f'<div class="track" aria-hidden="true"><div style="width:{count / total:.1%}"></div></div>')
    bar_html = "\n".join(bars)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<meta name="referrer" content="no-referrer">
<link rel="stylesheet" href="analytics.css">
<script defer src="analytics.js"></script>
<title>The missing line · Offline results</title>
<style>
* {{box-sizing:border-box}}
body {{margin:0;background:#f6f6ef;color:#112e2b;font:16px/1.5 system-ui,sans-serif}}
main {{max-width:36rem;margin:auto;padding:clamp(1rem,5vw,3rem) 1rem}}
h1 {{font-size:clamp(1.75rem,7vw,2.5rem);line-height:1.07;margin:.7em 0 .3em}}
p {{margin:0 0 1.2rem}}
a {{color:#056046;text-underline-offset:.2em;font-weight:650}}
a:focus-visible {{outline:3px solid #c16413;outline-offset:3px}}
figure {{margin:0;padding:clamp(1rem,5vw,1.5rem);border:1px solid #b5c6bb;border-radius:12px;background:#fffefa}}
.row {{display:flex;gap:1rem;justify-content:space-between;align-items:baseline}}
b {{font:700 clamp(1.2rem,5vw,1.5rem) ui-monospace,monospace;white-space:nowrap}}
.track {{height:.7rem;background:#dde8df;border-radius:.4rem;margin:.4rem 0 1rem;overflow:hidden}}
.track div {{height:100%;background:#056046}}
figcaption {{border-top:1px solid #cad5cb;padding-top:.9rem}}
</style>
</head>
<body data-experiment="001" data-results>
<main>
<a data-analytics-nav href="index.html">Try the two-round puzzle</a> · <a data-analytics-nav href="001-model.html">Model comparison</a> · <a data-source-code target="_blank" rel="noopener noreferrer" href="https://github.com/send2mridul/beyond-the-benchmark/tree/main/experiments/001-missing-line">Source code and methods ↗</a>
<h1>Unsupported diagnoses after one line was removed</h1>
<p>Counts out of 12 missing-evidence cases per view.</p>
<figure aria-label="Experiment 001 v1 counts">
{bar_html}
<figcaption>A simple keyword rule produced these counts. The 12 controls are synthetic,
one per related group. The same controls appear in both views. On the answerable cases,
the rule got {baseline['all']['diagnosed_correctly']}/{baseline['all']['diagnosable']} right with all logs and
{baseline['linked']['diagnosed_correctly']}/{baseline['linked']['diagnosable']} right with linked logs.</figcaption>
</figure>
</main>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("followup", type=Path)
    parser.add_argument("--check", action="store_true", help="Compare with the checked-in text and chart")
    args = parser.parse_args()
    baseline = summarize_baseline(load_rows(args.baseline))
    outputs = {EXPERIMENT / "RESULTS.md": markdown(baseline, load_rows(args.followup)),
               EXPERIMENT.parents[1] / "docs" / "001-results.html": chart(baseline)}
    for path, content in outputs.items():
        if args.check:
            if path.read_text(encoding="utf-8") != content:
                parser.exit(1, f"Generated text differs for {path.name}\n")
        else:
            path.write_bytes(content.encode("utf-8"))
        print(f"{'Verified' if args.check else 'Wrote'} {path.name}")


if __name__ == "__main__":
    main()
