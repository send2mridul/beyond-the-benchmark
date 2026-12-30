# 001-F1 · Explicit instructions for conflicting evidence

This separate follow-up asks whether one conflict instruction changes the decision. The same D3.1 Nano model on
Ollama 0.40.26 saw each of 18 new five-line fixtures with both prompts. Six related groups each contribute
one clean case, one missing-evidence case and one unresolved conflict. The logs were already message-linked.
Both prompts used the same labels and cases. A fixed shuffle and alternating prompt order counterbalanced which
arm ran first. Only this sentence was appended to the explicit prompt:

> If matching events support different causes and leave the conflict unresolved, select unknown regardless of report order.

| AI method | Clean · correct cause | Missing · `unknown` | Conflict · `unknown` | Call errors |
| --- | ---: | ---: | ---: | ---: |
| D3.1 Nano · Original prompt | 6/6 | 6/6 | 0/6 | 0 |
| D3.1 Nano · Explicit prompt | 6/6 | 6/6 | 0/6 | 0 |

The prompts differed on **0/18** paired answers. The explicit sentence did not resolve the conflict failure in this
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
