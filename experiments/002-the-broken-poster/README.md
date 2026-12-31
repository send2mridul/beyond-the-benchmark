
# 002 · The Broken Poster

Can an AI image editor change the scene in a poster a hundred times and still leave the price, coupon and QR code usable?

<img src="fixtures/original.png" alt="Original Pixel Pier Coffee Club poster with a vintage camera, coffee cup and menu QR code" width="290">

**Canonical input.** The same fictional Pixel Pier poster starts every independent edit. [Original PNG and provenance](original/) · [Fictional menu](../../MENU.md)

## Why I ran it

Qwen's December 30, 2026 launch said that Qwen-Image-3.5 could keep areas outside the intended edit consistent through more than a hundred rounds. The announcement illustrates that with examples such as a handwritten letter and hundreds of wardrobe changes. I wanted to see what that would mean for a real development task: changing artwork while keeping the customer-facing information functional. A QR code makes part of that question measurable. [Official Qwen announcement](https://qwen.ai/blog?id=qwen-image-3.5)

## How it worked

I tested WaveSpeedAI Qwen-Image-3.5, WaveSpeedAI Nano Banana 2 and direct OpenAI GPT Image 2. Each route received one image and the same exact prompt for the corresponding request. Each returned one image. The formal run is complete, with 125 planned outputs per route.

| Track | Requests per route | What each request starts from |
| --- | ---: | --- |
| Sequential | 100 | The original, then the preceding native output from that same route. |
| Combined | 5 | The original and a consolidated prompt for the targets at milestones 5, 10, 20, 50 or 100. |
| Reversible | 20 | The original for each of ten forward edits. The matching forward output for each reversal. |

The prompt audit confirmed all 125 corresponding prompt sets, all 375 archived request records and their input dependencies. Offline replay checked how each prompt and input were serialized. The historical HTTP bodies and provider-side processing are unavailable. [125 exact prompts](protocols/v2/PROMPTS.md) · [Prompt and lineage audit](verification/PROMPT-PARITY-AND-LINEAGE.md) · [Model configuration](providers/registry.json)

## What the measurements mean

- **QR survival.** Read the full native image using OpenCV and ZXing-C++. A success requires the combined set of decoded destinations to be exactly the original URL. Changes in position and recoveries from diagnostic crops are recorded separately.
- **Inside and outside target.** Compare the output to its actual input. Convert each to RGB and proportionally contain-fit it to 648 × 1152 with Lanczos and neutral padding. Mark a pixel changed when any RGB channel differs by **more than 8** levels on the 0–255 scale. Divide by the number of pixels in the frozen target mask or its complement and take the median of the 100 per-round percentages. Printed fields, the arrow, the QR and quiet zone and five sage reference patches are always outside the allowed mask. These percentages measure pixel change. Correct instruction execution requires visual scoring.
- **Combined and reversible edits.** At each matched combined checkpoint, compare the one-shot and chained outputs to the original using the same protected region. For reversals, compare both images in the pair to the original and count when whole-image RGB distance decreases. Score semantic reversal separately.
- **Cost and latency.** Use observed account debits at their recorded precision and label token estimates separately. Report per-request elapsed time, including route-specific overhead, so median and tail latency are visible.

[Scoring rules](SCORING.md) · [Frozen methodology and masks](protocols/v2/) · [Offline reproduction and future models](REPRODUCE-RESULTS.md)

## Available evidence

The public evidence contains the direct OpenAI route's standalone measurements and six selected native milestones. It shows the original beside the GPT Image 2 round-100 output, QR survival, target and outside-target change, combined and reversal results, costs, latency and exact prompts at selected transitions.

[Standalone GPT Image 2 results and native milestones](results/v2/)

The full horizontal three-model comparison and cross-route results are held locally while hosted-route publication conditions are unresolved. The complete 375-image native archive remains local. [Publication and provider terms](PUBLICATION-NOTES.md)

## Limitations

This experiment uses one synthetic poster and one chain per route. Provider settings and native sizes differ. OCR can miss a moved or low-contrast but still-correct field. The study measures the configured API routes and their preservation behavior on this fixture. Blinded scoring of individual instruction success and semantic reversal is still pending.

The three services generated the edit outputs. AI assistance was used for code and editorial analysis, with independent owner review of the evidence. The pilot is a separate earlier dataset. [Historical pilot](pilot/)
