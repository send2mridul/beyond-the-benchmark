# 001 · If one log line disappears, does the answer change?

Test the difference between guessing a blocker and recognizing when a diagnosis is unsupported. All identifiers, services and events are fictional. No real transactions, system access or application logs are required.

## Try it

From this directory with Python 3.10+ (standard library only, use `py -3` on Windows if needed):

```sh
python incident.py --show
python -m unittest -v
python incident.py --out runs/check.json
```

On Windows PowerShell you can run `py -3 incident.py` as the one-command offline path. The same baseline runs with `python incident.py` on other Python 3.10+ installations. The verified runs used Windows 11 Pro and Python 3.14.2. Use a new output filename for each run. The [browser puzzle](../../docs/index.html) is a hand-written illustration. Open the downloaded file locally. See the [rule-only tables](RESULTS.md), [model results](MODEL-RESULTS.md) and [model comparison charts](../../docs/001-model.html).

## Test design

12 groups × (3 possible blockers + 1 shared unknown control) = **48 cases**. A group shares order, trace, queue and unrelated events. Three versions add one decisive line each: address review, inventory shortage or worker outage. Remove that line from any version and all three explanations become indistinguishable. The shared control is counted once. It tests what can be supported, regardless of which event was actually hidden.

Each method sees two views:

- **All** contains every event, including three plausible distractors for other orders.
- **Linked** includes the order's lines plus exact message-ID matches across traces. It uses neither the blocker label nor the hidden evidence key.

A keyword checker recognizes one phrase per cause, returns unknown on zero or conflicting matches, and ignores identifiers. It is intentionally brittle. The optional model gets the same lines plus the target order and a fixed four-way question. The expected answer and fixture metadata stay outside the request. A correct selection establishes which option the model picked.

### Reference run · Python 3.12.16 · synthetic seed 8391

| Keyword checker | Correct on answerable | Guessed with missing evidence | Correct label repeated after removal |
|---|---:|---:|---:|
| All | 9/36 | 6/12 | 6/9 |
| Linked | 9/36 | 0/12 | 0/9 |

The last column considers only originally correct answers and looks up the shared control within the same group. A detector that always says unknown would also have zero unsupported diagnoses, but would solve nothing. [Reference rows](baseline.json) omit timing. Reproduce with the same Python version to minimize random-generator differences.

Small, dependent fixtures with only four phrasings per cause. Line count can hint at missingness. Decoys, stable IDs and the one-hop relation are controlled simplifications. This is a diagnostic exercise, not a production accuracy estimate. A harder follow-up replaces the removed line with neutral text to hold length constant and tests unseen templates. Noisy logs may lack IDs entirely.

## V2 · Keep the line count fixed

The original fixtures, prompt, score and reference rows stay frozen. `followup.py` reuses the 12 original groups' IDs and unrelated events. A fixed seed shuffles where the decoys appear, with positions kept identical within each group. Each group has three clean alternatives with one supported cause, one missing control with a neutral line in the cause's slot, and one conflict control with simultaneous reports for two causes on the target message. Every case has eight All lines and five Linked lines. Each cause has an unseen phrase outside the original fixture templates, used in six groups. Text length and model token count can still vary.

Each method uses the same inputs and scoring within each view. Measure supported diagnoses on the 36 clean alternatives and correct `unknown` selections separately on the 12 missing and 12 conflict controls. Track runtime errors separately from `unknown`. The methods are the original keyword rule, a fixed phrase list that first correlates IDs, and an always-unknown sanity check. The optional decision-model method uses the original prompt and labels. End a model run on a setup error or after three scored errors and keep the error records. The full v2 plan has one warm-up and 120 scored calls when the model is enabled.

```sh
python followup.py --out runs/equal-lines.json
python report.py runs/check.json runs/equal-lines.json --check
```

Twelve groups yield related alternatives, so repeating a phrase across six IDs is six fixture rows and one phrasing test. Stable exact IDs make the linking step straightforward. The stronger rule uses more cues as well as linking internally, so its clean-case score cannot isolate the effect of either change. The [results](RESULTS.md) show where that rule still missed an event.

## Follow an order across the queue

Retain the producer's enqueue event with both `order=` and `msg=`. Log that same stable message ID and the consumer's outcome on the other side, even when the trace ID changes. First filter to the order and its message IDs. If you only find a receipt, keep the cause open.

For a UTF-8 log with whitespace-delimited fields, run this from the experiment directory:

```sh
python follow_message.py O-42 dispatch.log
```

The helper prints the original lines in order. With no shared message ID, it can only show lines that name the order. When one message fans out to several consumers, it returns every matching branch and cannot tell which branch controls the order's state. If a branch emits a new message ID, log an explicit parent-to-child handoff. If IDs are reused across queues or tenants, include their scope or a unique event ID before treating matches as evidence. This helper uses text fields and one hop. OpenTelemetry messaging uses propagated creation context and span links to relate producer and consumer spans. [Messaging span conventions](https://opentelemetry.io/docs/specs/semconv/messaging/messaging-spans/)

## Optional local model run

The Ollama adapter follows the [System One decision API](https://docs.ollama.com/capabilities/decision) for [D3.1 Nano](https://ollama.com/library/d3.1-nano). Ollama [v0.40.23](https://github.com/ollama/ollama/releases/tag/v0.40.23) added local support for this model. On Windows with NVIDIA, the standalone release needs both `ollama-windows-amd64.zip` and `ollama-windows-amd64-mlx.zip` extracted into the same folder. The MLX CUDA bundle supplies the model's runtime. Download the official [v0.40.26 assets](https://github.com/ollama/ollama/releases/tag/v0.40.26) and check their hashes before extracting. See the [Ollama Windows instructions](https://docs.ollama.com/windows).

From the directory containing the executable, start the server separately in Windows PowerShell. These settings apply to that session. The server log should confirm the loopback bind and cloud-disabled mode.

```powershell
$env:OLLAMA_HOST = '127.0.0.1:11434'
$env:OLLAMA_NO_CLOUD = '1'
.\ollama.exe serve
```

Run these portable benchmark commands from the experiment directory, with `ollama` on your PATH. In Windows PowerShell you can also use the full path to `ollama.exe` or replace `python` with `py -3`. Downloading weights requires internet. The benchmark client contacts only the local server, bypasses proxies and redirects, and checks for a local model digest before scoring.

```sh
ollama --version
ollama pull d3.1-nano
```

For the reported run, the Ollama version was `0.40.26`. Check that the `d3.1-nano:latest` entry from the local `/api/tags` endpoint has the full digest in [model-environment.json](model-environment.json). For example, in PowerShell run `(Invoke-RestMethod 'http://127.0.0.1:11434/api/tags').models | Select-Object name,digest`. Then run the smoke tests:

```sh
python incident.py --model --smoke --out runs/smoke.json
python followup.py --model --smoke --out runs/equal-smoke.json
```

Confirm each smoke command succeeds with zero call errors before starting its full batch. Give each run a fresh output name.

```sh
python incident.py --model --out runs/full.json
python followup.py --model --out runs/equal-full.json
```

Each full pass has one unscored warm-up followed by 96 scored calls in V1 or 120 in V2. Smoke mode evaluates one group. Check `ollama ps` or `/api/ps` during the batch for placement. For comparable RTX 4060 device readings, start the following from a separate terminal around each full command and stop sampling when scoring finishes. Take an idle reading before loading the model to show the background VRAM use.

```sh
nvidia-smi --id=0 --query-gpu=utilization.gpu,memory.used,memory.total --format=csv,noheader,nounits -lms 200
```

The model runs sequentially. Each row's `elapsed_ms` is client-observed response time. Compare median and nearest-rank p95 separately by view and exclude the smoke and warm-up calls. GPU utilization and VRAM readings cover the whole device and include other Windows activity. Keep GPU placement and GPU utilization as separate measurements.

On the Windows test machine, the first cold request timed out at 120 seconds before scoring. A separate local probe reused the same unscored warm-up and gave it up to six minutes. It returned in 40.8 seconds on the already-started runner. Both original smoke commands then finished with zero call failures, and the full commands used their original timeout, prompts and fixtures. The reported call latencies describe a warmed runtime. [Runtime and GPU measurements](model-environment.json)

Check the saved model reports and chart offline against the observed synthetic prediction rows and hardware summaries:

```sh
python model_report.py --check
```

## What the model did with ambiguous evidence

In V1, message linking raised D3.1 Nano from 19/36 to 30/36 clean diagnoses and reduced unsupported guesses from 8/12 to 0/12. In V2, linking raised clean diagnoses from 24/36 to 27/36 and reduced those guesses from 7/12 to 0/12. Six V2 clean cases improved and three worsened. In the linked view, the model correctly labeled all 12 stock cases, including the six uses of the unseen inventory phrase the correlated rule missed. It identified only 3/12 worker cases and called the other nine `unknown`.

The model never chose `unknown` on the 12 conflict cases in either V2 view. In group 3, the linked message carried one address review and one inventory report. With all logs, the model picked the nearby worker outage on other message IDs. With linked logs, it picked address review, although the inventory report still remained. In a separate probe, reversing just the two linked reports switched the model from address to stock in groups 0 and 3, and left the worker choice unchanged in group 1. These probes are outside the benchmark totals. They show that ordering can change the answer on some cases. The frozen prompt asks for one supported cause and does not give an explicit tie rule for simultaneous conflicting reports.

For an incident tool, require a matched outcome before proposing a cause. Route missing outcomes and unresolved same-message conflicts to an explicit `unknown` path. Ask the next investigator for the worker outcome or the event that resolves the conflict. Treat the model's selected label as a proposal to check against those linked rows.

## 001-F1 · Conflict instruction follow-up

A separate paired run tested one explicit conflict instruction on 18 new, message-linked cases. The original and explicit prompts agreed on all 18 decisions, including single-cause choices on every one of the six unresolved conflicts. See the [separate protocol, commands and results](CONFLICT-FOLLOWUP.md). V1 and V2 retain their original fixtures, prompt and scores.

## Further reading

- [Do We Need All the Logs?](https://arxiv.org/abs/2612.45127) asks what diagnostic information survives log filtering. This small test uses a different method and dataset.
- [OpenTelemetry messaging spans](https://opentelemetry.io/docs/specs/semconv/messaging/messaging-spans/) explains why producers and consumers may be connected by links. This fixture uses explicit message IDs as a simplified teaching device.
