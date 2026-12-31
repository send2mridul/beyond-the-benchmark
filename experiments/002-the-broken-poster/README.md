# 002 · The Broken Poster

**Revised v2 methodology draft · Execution pending**

A fictional coffee club advertises a photo walk for ₹199. Ask an AI editor to change the cup color. Should you also check whether the price, coupon and QR code survived?

<img src="fixtures/original.png" alt="Pixel Pier Coffee Club poster with a vintage camera, cup and menu QR code" width="270">

[Original and provenance](original/) · [Digital menu](../../MENU.md) · [Methodology](METHODOLOGY.md) · [Scoring](SCORING.md) · [Reproduce locally](REPRODUCE.md) · [Publication notes](PUBLICATION-NOTES.md)

## Pilot archive

The pilot applied a cup recolor, a one-bean addition and a combined bean removal and color restoration. Each later request used the previous native output unchanged. [Exact pilot prompts](protocols/pilot-v1.json)

| Editor | API model ID | Public pilot material |
|---|---|---|
| Qwen-Image-3.5 via WaveSpeedAI | `alibaba/qwen-image-3.5/edit` | [Three native images and round records](pilot/qwen-image-3.5/) |
| Nano Banana 2 via Gemini Express Mode | `gemini-3.1-flash-image` | Google result material is held locally pending a review of its benchmark disclosure conditions. |
| GPT Image 2 | `gpt-image-2` | [Three native images and round records](pilot/gpt-image-2/) |

[Round 1 comparison](comparisons/pilot/round-001.png) · [Round 2 comparison](comparisons/pilot/round-002.png) · [Round 3 comparison](comparisons/pilot/round-003.png) · [Findings and storage plan](pilot/README.md)

All publicly archived native pilot images decoded to the original menu URL with both readers. In two later GPT Image 2 outputs, the layout moved enough to mislead fixed-position OCR. Visual review confirmed the correct printed price, time and coupon. These observations belong to a small pipeline pilot.

## Formal protocol · revised v2 draft

[All 125 exact prompts](protocols/v2/PROMPTS.md) · [Prompt changelog](protocols/v2/CHANGELOG.md) · [State ledger and masks](protocols/v2/) · [Historical v1 draft](protocols/v1/)

The selected routes are WaveSpeedAI Qwen-Image-3.5, WaveSpeedAI Nano Banana 2 and OpenAI GPT Image 2. Final execution authorization is pending. Pixel Pier Coffee Club is fictional and accepts no bookings, orders or payments.
