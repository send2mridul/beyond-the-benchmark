# 002 · The Broken Poster

**Status: In preparation**

A fictional coffee club advertises a photo walk for ₹199. Ask an AI editor to change the color of the cup. Should you also check whether the price, coupon, and QR code survived?

<img src="fixtures/original.png" alt="Pixel Pier Coffee Club poster with vintage camera, coffee cup, and menu QR code" width="270">

[Scan destination and digital menu](../../MENU.md) · [Methodology and offline checks](METHODOLOGY.md) · [Exact fixture and ground truth](fixtures/ground_truth.json)

## What we’ll test

- Can models carry out a local edit while preserving the price, time, coupon, and working QR?
- Do repeated edits degrade protected details or undo earlier changes?
- How do sequential, combined, and reversible edits differ?

| Model | API model ID |
|---|---|
| Qwen-Image-3.5 via WaveSpeedAI | `alibaba/qwen-image-3.5/edit` |
| Nano Banana 2 via Gemini Express Mode | `gemini-3.1-flash-image` |
| GPT Image 2 | `gpt-image-2` |

From this directory, install the dependencies and run `python experiment.py preflight`. Use `python -m unittest discover -s tests -v` to check the offline pipeline. These commands require no API keys. The benchmark instructions and budget are pending a separate freeze.

Pixel Pier Coffee Club is fictional. It accepts no bookings, orders, or payments.
