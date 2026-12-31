# Pixel Pier methodology

## Question and controls

Can successive image edits carry out each instruction while keeping the poster's QR functional, preserving its numbers and wording, and retaining earlier changes? A byte-identical copy is the appearance control. It must also fail instruction completion when an edit requires a change. The comparison is in preparation. The precise instructions, usage budget, and final scoring protocol will be frozen before generation is authorized.

The fixture is a 648 × 1152 RGB PNG. Its manifest records the checksum, original file properties, source transcription, hand-traced polygons, and clean sage samples. The artwork has no standalone `20% OFF` label or bottom decorative rules. The coupon is `SAVE20`. The test inserts an unexpected discount into a synthetic control. It cannot remove a line that is absent in the source.

## Round execution and integrity

For each model, start with identical input bytes. In sequential and reversible tracks, pass the last provider output back unchanged whenever the endpoint accepts it. Log every adaptation with its input and output hashes. In the combined track, use the original and the frozen combined instruction. Keep model-specific settings fixed and record the exact settings, widths, heights, file types, timings, usage, and model revision when the provider returns one.

Request roughly 1K portrait at 9:16. Use the untouched fixture as the common reference and normalize comparison copies to 648 × 1152 with proportional containment. Retain every native output and score QR at native size before any resize. Record unexpected aspect ratio, padding, and resolution explicitly. Never feed an evaluation copy back to the model by default.

The offline archive uses exclusive round directories and immutable writes. Reserve a round before submission, record a provider job ID when available, and persist the exact returned bytes before calculating scores. Stop on ambiguous submissions, insufficient quota, the approved spend cap, unavailable model, or missing or inconsistent artifacts. On restart, resume polling the known job or recover its saved bytes. Resolve a pending round with unknown status before submitting anything again. Keep raw outputs, prompts, runs, and privately reviewed assets outside tracked Git content.

## Automated and reviewed scoring

| Signal | Procedure |
|---|---|
| QR | OpenCV and ZXing-C++ independently inspect the image. Record the full-image payloads, expected destination, and a labeled crop diagnostic. Transport to the URL is verified separately without authentication. |
| Text | Local RapidOCR reads each protected field and the full poster. Record raw text, confidence, field status, CER, and numeric differences. Normalize Unicode and spacing. A matched price number cannot by itself confirm the rupee glyph. A low-confidence OCR mismatch requires human review. |
| Visual drift | Compare normalized copies with grayscale SSIM, RGB absolute difference, percentage of pixels changed by more than 8 RGB levels, CIEDE2000 under sRGB/D65, and Laplacian-variance ratios. Use the original polygons and exclude only the requested edit masks from the protected aggregate. Padding remains visible and measurable. |
| Object geometry | SIFT correspondences and a robust partial affine fit estimate translation and uniform scale where enough textured features match. Missing matches, missing or new objects, shape distortion, and detail loss require human review. |
| Instruction completion | Review the requested region and earlier accepted changes. Record the manual criteria and judgment separately from the automatic measurements. |

The local controls exercise price, coupon, time, unexpected discount, QR corruption, a valid wrong URL, QR translation, background drift, lens blur, JPEG encoding, and a byte-identical copy. A standalone QR shift is flagged at 12 pixels in this setup. The current visual thresholds include mean ΔE00 ≥ 3 in three clean background samples and lens sharpness ratio below 0.72. Keep the raw scores and confusion flags. The controls are deterministic and narrow. They validate expected signals under known changes. They are not evidence of general accuracy or any provider's quality.

The visual region overlay and sample coordinates are separate from the fixture. QR display tests use software decoders at specified sizes and lossy compression levels. The three-up images are simulated feed layouts. Neither test estimates what a phone camera can scan in a real-world setting.

## Offline run

```powershell
python -m pip install -r requirements.txt
python experiment.py preflight
python -m unittest discover -s tests -v
```

The preflight writes local reports and previews under `runs/`. To evaluate a locally saved image, use `python experiment.py evaluate PATH --out runs/check`. Add `--edited-region` for each approved mask to omit from protected-region metrics. This command never sends a generation request.

Derive images from a private, verified round archive with `python experiment.py archive-views --archive PATH --out runs/views`. Run it as rounds complete. Matching rounds receive three- and four-panel comparisons. Each completed round receives four heatmaps. Milestones also receive region crops and publication layouts. Record manually confirmed crop findings under `confirmed_findings` in the human review, mapping a region ID to a short caption. For a finished run, add `--timelapses` and use a local FFmpeg with H.264 support. The exporter uses held frames from saved rounds. It makes no requests to providers.
