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

[Run the experiment](experiments/001-missing-line/) · [Local model results](experiments/001-missing-line/MODEL-RESULTS.md) · [Model comparison charts](docs/001-model.html) · [Conflict instruction follow-up](experiments/001-missing-line/CONFLICT-FOLLOWUP.md) · [Interactive puzzle source](docs/index.html)

With Python 3.10+ from the repository root, run the offline baseline in one command:

```sh
python experiments/001-missing-line/incident.py
```

Or open `docs/index.html` locally for two rounds in a browser. No installation or model needed for the puzzle.

**First finding.** A deliberately simple keyword checker got 9 of 36 answerable cases right in both views. When the decisive line was removed, it repeated 6 of those 9 correct labels with no evidence for that order in the unfiltered logs. Filtering by linked message IDs eliminated those unsupported guesses in this sample. A correct answer alone can hide a bad debugging method.

In the [equal-line-count model run](experiments/001-missing-line/MODEL-RESULTS.md#v2--equal-line-counts-within-each-view), D3.1 Nano went from 24/36 to 27/36 correct diagnoses after message-ID filtering. Its unsupported guesses on missing evidence fell from 7/12 to 0/12. It still picked a single cause in all 12 conflicting cases in each view. A Python rule that matched IDs before checking phrases got 30/36 clean cases right and abstained on all 12 missing and all 12 conflicting cases. These counts describe synthetic fixtures. The practical rule is to follow the message ID, then check that the matching outcomes agree before assigning one cause.

In the separate [001-F1 follow-up](experiments/001-missing-line/CONFLICT-FOLLOWUP.md), adding an explicit conflict instruction changed 0 of 18 paired decisions. Both prompts chose a cause on all six new unresolved conflicts.

## 002 · The Broken Poster

A fictional coffee club advertises a photo walk for ₹199. I asked three AI editors to change the scene a hundred times and checked whether the price, coupon and QR code survived.

<img src="experiments/002-the-broken-poster/fixtures/original.png" alt="Pixel Pier Coffee Club photo walk poster" width="235">

The full protocol and prompt audit are public, together with a standalone GPT Image 2 evidence sample. [Study and methodology](experiments/002-the-broken-poster/) · [Selected results](experiments/002-the-broken-poster/results/v2/) · [Digital menu](MENU.md)
