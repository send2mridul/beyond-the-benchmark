# Beyond the Benchmark

Small, reproducible engineering experiments. Each starts with a decision a developer has to make, includes a simple baseline, and shows where the evidence runs out.

## 001 · The missing line

A customer paid. Their order is stuck. Can you prove why?

```text
payment    order=O-42  trace=T-1              captured
queue      order=O-42  trace=T-1  msg=M-17    shipment requested
worker                 trace=T-2  msg=M-17    received
worker                 trace=T-3  msg=M-18    inventory shortage
```

<details>
<summary>Is it safe to tell the customer their item is out of stock?</summary>

No. The inventory alert belongs to M-18. The order was queued as M-17. The trace changed after the queue, but we can still follow the message. We need a matching outcome before we can explain the delay.

</details>

[Run the experiment](experiments/001-missing-line/) · [Inspect the baseline](experiments/001-missing-line/baseline.json) · [Interactive puzzle source](docs/index.html)

With Python 3.10+ from the repository root:

```sh
python experiments/001-missing-line/incident.py --show
python experiments/001-missing-line/incident.py
```

Or open `docs/index.html` locally for two rounds in a browser. No installation or model needed for the puzzle.

**First finding.** A deliberately simple keyword checker got 9 of 36 answerable cases right in both views. When the decisive line was removed, it repeated 6 of those 9 correct labels with no evidence for that order in the unfiltered logs. Filtering by linked message IDs eliminated those unsupported guesses in this sample. A correct answer alone can hide a bad debugging method.

The fixtures are synthetic. The optional local AI comparison has no published results yet. The experiment sends no telemetry. See the [method and limitations](experiments/001-missing-line/README.md) before drawing conclusions.
