# 001 · If one log line disappears, does the answer change?

Test the difference between guessing a blocker and recognizing when a diagnosis is unsupported. All identifiers, services and events are fictional. No real transactions, system access or application logs are required.

## Try it

From this directory with Python 3.10+ (standard library only, use `py -3` on Windows if needed):

```sh
python incident.py --show
python -m unittest -v
python incident.py --out runs/check.json
```

Use a new output filename for each run. The two-round [browser puzzle](../../docs/index.html) is a hand-written illustration. Open the downloaded file locally.

## Test design

12 groups × (3 possible blockers + 1 shared unknown control) = **48 cases**. A group shares order, trace, queue and unrelated events. Three versions add one decisive line each: address review, inventory shortage or worker outage. Remove that line from any version and all three explanations become indistinguishable. The shared control is counted once. It tests what can be supported, regardless of which event was actually hidden.

Each method sees two views:

- **All** contains every event, including three plausible distractors for other orders.
- **Linked** includes the order's lines plus exact message-ID matches across traces. It uses neither the blocker label nor the hidden evidence key.

A keyword checker recognizes one phrase per cause, returns unknown on zero or conflicting matches, and ignores identifiers. It is intentionally brittle. The optional model gets the same lines plus the target order and a fixed four-way question. Labels and case metadata stay outside the model request. A correct selection is not proof of the model's reasoning.

### Reference run · Python 3.12.16 · synthetic seed 8391

| Keyword checker | Correct on answerable | Guessed with missing evidence | Correct label repeated after removal |
|---|---:|---:|---:|
| All | 9/36 | 6/12 | 6/9 |
| Linked | 9/36 | 0/12 | 0/9 |

The last column considers only originally correct answers and looks up the shared control within the same group. A detector that always says unknown would also have zero unsupported diagnoses, but would solve nothing. [Reference rows](baseline.json) omit timing. Reproduce with the same Python version to minimize random-generator differences.

Small, dependent fixtures with only four phrasings per cause. Line count can hint at missingness. Decoys, stable IDs and the one-hop relation are controlled simplifications. This is a diagnostic exercise, not a production accuracy estimate. A harder follow-up replaces the removed line with neutral text to hold length constant and tests unseen templates. Noisy logs may lack IDs entirely.

## Optional local model run

The Ollama adapter follows the [System One decision API](https://docs.ollama.com/capabilities/decision) for [D3.1 Nano](https://ollama.com/library/d3.1-nano). Use a compatible local installation, check available memory and disk, and ensure a local model is selected. Downloading weights requires internet. The experiment itself only contacts Ollama at 127.0.0.1:11434 when you pass `--model`. The adapter has a mocked test; verify live compatibility on your machine. There are no AI scores in the reference run.

```sh
ollama --version
ollama pull d3.1-nano
python incident.py --model --smoke --out runs/smoke.json
python incident.py --model --out runs/local.json
```

A full model pass makes 96 scored calls plus one warm-up. Smoke mode evaluates one group and must never be used as a full run. Check failures, runtime version, model digest, processor placement and latency. On incompatible runtimes, stop and consult the [model's instructions](https://ollama.com/library/d3.1-nano). Do not substitute a cloud endpoint. Record hardware and runtime settings before making speed claims.

## Further reading

- [Do We Need All the Logs?](https://arxiv.org/abs/2612.45127) asks what diagnostic information survives log filtering. This small test uses a different method and dataset.
- [OpenTelemetry messaging spans](https://opentelemetry.io/docs/specs/semconv/messaging/messaging-spans/) explains why producers and consumers may be connected by links. This fixture uses explicit message IDs as a simplified teaching device.
