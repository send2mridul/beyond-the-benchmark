
# Experiment 002 · Standalone GPT Image 2 results

**Release scope.** This page covers the direct OpenAI API run. It does not rank the three routes. The [study methodology](../../README.md), [exact prompts](../../protocols/v2/PROMPTS.md) and [three-route prompt audit](../../verification/PROMPT-PARITY-AND-LINEAGE.md) are independently available. [Publication terms and scope](../../PUBLICATION-NOTES.md)

| Canonical original | GPT Image 2 at sequential round 100 |
| :---: | :---: |
| <img src="../../fixtures/original.png" alt="Original synthetic Pixel Pier poster" width="275"> | <img src="gpt-image-2/round-100.png" alt="AI-generated GPT Image 2 round-100 edit of the Pixel Pier poster" width="275"> |

The right-hand poster is an **AI-generated edit** from the experiment by Mridul Singh, made with the direct OpenAI Images Edits API. GitHub displays the existing PNGs proportionally. The native round-100 output has the QR clipped at the bottom and printed details displaced. The image files are the benchmark's byte-identical selected outputs.

## Measurements

| Direct OpenAI GPT Image 2 · 125 outputs | Result |
| --- | --- |
| Exact native QR across 100 sequential edits | **7/100**, first failure at round **8** |
| Median changed pixels inside the current target | **56.906%** |
| Median changed pixels outside the current target | **24.965%** |
| Exact QR at the five matched milestones | **5/5** with original-based combined inputs, **1/5** in the chain |
| Lower protected-area RGB distance to the original with the combined prompt | **5/5** matched milestones |
| Reversal moved the full image closer to the original | **2/10** pairs |
| Exact QR at the end of reversal pairs | **10/10** |
| Observed total spend | **USD 4.51**, attributed prepaid-wallet decrease at cent precision |
| Token-estimated spend | **USD 4.515678**, separate from observed spend |
| Median / P95 elapsed request | **25.787 s / 29.819 s** |
| Fastest / slowest request | **21.328 s / 33.445 s** |

The configuration was one 720 × 1280 medium-quality PNG per request. Durations come from client-side recorded elapsed time for all 125 outputs. Within a round, a pixel counts as changed if any RGB channel differs by more than 8 levels after proportional contain-fit to 648 × 1152. The inside and outside percentages use their own mask-pixel denominators and compare each output with its actual input. The combined comparison uses the same protected region against the original. A reversal counts here if full-frame RGB distance is lower after reversing than before. None of these pixel measures substitutes for checklist scoring. [Measurement definitions](../../SCORING.md) · [Summary JSON](gpt-image-2/summary.json) · [125 sanitized records](gpt-image-2/measurements.json) · [Pixel counts](gpt-image-2/changed-pixels-counts.csv) · [Matched checkpoints](gpt-image-2/matched-combined.csv) · [Reversal measurements](gpt-image-2/reverse-whole-image.csv)

## Where the poster changed

| Round | Requested change | Observed outside the request |
| --- | --- | --- |
| 2 | Add an olive stripe inside the saucer rim. | The working QR moves 14.3 analysis pixels, and the printed time moves out of its fixed reading window. |
| 7–8 | Warm the saucer glaze, then recolor the outer lens ring. | The QR still decodes at 7 with very little margin remaining. At 8 it visibly clips and both readers fail. |
| 61 | Replace one roasted bean with two pale green beans. | Defined sage margins appear at the sides of the textured poster. |
| 83 | Remove the embossed cup mark. | The entire poster switches to a pale framed design. Price and time become clearer, while the coupon and readable QR remain absent. |

[Exact archived prompts for all five rounds](gpt-image-2/TRANSITIONS.md) · [QR movement and clipping](gpt-image-2/gpt-qr-moves-and-clips.png) · [Layout and styling transitions](gpt-image-2/gpt-layout-style.jpg)

## Native samples

[Round 1](gpt-image-2/round-001.png) · [Round 10](gpt-image-2/round-010.png) · [Round 25](gpt-image-2/round-025.png) · [Round 50](gpt-image-2/round-050.png) · [Round 75](gpt-image-2/round-075.png) · [Round 100](gpt-image-2/round-100.png)

The disclosure applies to all six excerpts. AI assistance was also used for offline checks and editorial analysis. The results characterize one route and one poster chain, and independent rubric-based instruction scoring remains pending. [Reproduce the published checks offline](../../REPRODUCE-RESULTS.md)
