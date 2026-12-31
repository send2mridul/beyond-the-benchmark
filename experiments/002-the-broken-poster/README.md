# 002 · The Broken Poster

**Partial pilot · Full benchmark pending**

A fictional coffee club advertises a photo walk for ₹199. Ask an AI editor to change the cup color. Should you also check whether the price, coupon and QR code survived?

<img src="fixtures/original.png" alt="Pixel Pier Coffee Club poster with a vintage camera, cup and menu QR code" width="270">

[Original and provenance](original/) · [Digital menu](../../MENU.md) · [Methodology](METHODOLOGY.md) · [Reproduce the offline evaluation](REPRODUCIBILITY.md)

## Pilot archive

The pilot applied a cup recolor, a one-bean addition and a combined bean removal and color restoration. Each later request used the previous native output unchanged. [Exact pilot prompts](protocols/pilot-v1.json)

| Editor | API model ID | Public pilot material |
|---|---|---|
| Qwen-Image-3.5 via WaveSpeedAI | `alibaba/qwen-image-3.5/edit` | [Three native images and round records](pilot/qwen-image-3.5/) |
| Nano Banana 2 via Gemini Express Mode | `gemini-3.1-flash-image` | Google result material is held locally pending a review of its benchmark disclosure conditions. |
| GPT Image 2 | `gpt-image-2` | [Three native images and round records](pilot/gpt-image-2/) |

[Round 1 comparison](comparisons/pilot/round-001.png) · [Round 2 comparison](comparisons/pilot/round-002.png) · [Round 3 comparison](comparisons/pilot/round-003.png) · [Findings and storage plan](pilot/README.md)

All publicly archived native pilot images decoded to the original menu URL with both readers. In two later GPT Image 2 outputs, the layout moved enough to mislead fixed-position OCR. Visual review confirmed the correct printed price, time and coupon. These observations belong to a small pipeline pilot.

## Formal protocol draft for review

[100 sequential instructions](protocols/v1/sequential.json) · [5 one-shot milestone prompts](protocols/v1/combined.json) · [10 edit and reversal pairs](protocols/v1/reversible.json) · [Scoring rules](protocols/v1/scoring.json) · [Settings and integrity](protocols/v1/)

The full benchmark remains pending. The draft is open for review. Pixel Pier Coffee Club is fictional and accepts no bookings, orders or payments.
