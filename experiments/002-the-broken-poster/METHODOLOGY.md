# Pixel Pier methodology

The study asks whether successive local edits preserve the poster's information, composition and earlier successful edits. The [source fixture](fixtures/original.png) is a 648 × 1152 RGB PNG. Its [ground truth](fixtures/ground_truth.json) records verified text, shapes and color patches. The discount is represented by the coupon SAVE20. There is no standalone discount line on the source.

## Tracks

| Track | Input to each request | Requests per model |
|---|---|---:|
| Sequential | Original for the first round, then the exact native output of the preceding round | 100 |
| Combined | Original for each independent one-shot reconstruction of five sequential milestone states | 5 |
| Reversible | Original at the start of each independent pair, followed by that pair’s edited image | 20 |

The three-round pilot exercised checkpoints, evaluation and image comparisons with its own prompts. Its settings are near 1K portrait. WaveSpeed uses a 1K aspect-ratio preset and disables its documented prompt expansion. Google uses the Express 1K portrait preset. OpenAI uses 720 × 1280 medium PNG and its fixed input fidelity. Record native dimensions, format, usage and version when supplied. Settings constrain comparability because output dimensions, provider scheduling and internal resampling can differ. Exact native bytes carry to the next round. Incompatible formats stop the sequence pending an approved and documented adaptation.

## Primary outcomes

| Measure | How to read it |
|---|---|
| QR functionality | Decode the full native image using both OpenCV and ZXing-C++. Record per-decoder payloads and agreement. Classify the native result as exact, unreadable, changed destination or conflicting. A separately mapped isolated native crop can explain a failure. A resized diagnostic or a successful URL fetch has a separate interpretation. |
| Numerical and text preservation | Record raw OCR, confidence and character error rate by field, plus printed price, time and coupon as reviewed. The source OCR reads the rupee glyph as R. Read the glyph visually when ambiguous. If fixed-position OCR misses shifted text, compare the native image and retain both readings. |
| Current edit and earlier edits | Check each row’s acceptance criteria and the active prior states listed in the protocol. Record pass, partial, fail, uncertain or not applicable per criterion. The unchanged control preserves appearance but fails a requested edit. A functional price or QR failure remains a distinct failure. |

Assign separate reviewers where feasible and resolve disagreements by recording both readings and the basis for adjudication. Pilot reviews were done by one reviewer. Layout, sharpness or attractiveness cannot replace the functional outcomes.

## Secondary measurements

- Compare native composition and a 648 × 1152 analysis copy using proportional containment. Save padding and resize geometry, RGB absolute differences, changed pixels above eight RGB levels, CIEDE2000, protected grayscale SSIM and the Laplacian-variance ratio. The analysis performs no cropping or stretching. Original reference patches remain in the protection mask even when an edit is allowed in a larger region.
- Report original-to-current and previous-to-current drift separately. The former may include intentional edits from prior rounds. The latter can expose unintended changes from this request outside the target region. For reversals, measure original-to-final distortion inside the target and elsewhere separately.
- Report a SIFT/RANSAC aligned SSIM diagnostic where widely distributed matches exist. It measures appearance after registration and omits invalid padded overlap. Keep raw SSIM and the affine transform so that alignment cannot hide layout drift.
- Object alignment estimates position and scale. Human review covers appearance changes, missing or additional objects, fine detail and instruction completion. Uncertainty remains explicit for low-detail or unmatchable regions.
- Report end-to-end latency, including WaveSpeed upload and polling, and commercial price estimates separately from account debits. The pilot cannot establish a general latency ranking or model winner.

The controls cover a changed price, coupon and time, unexpected discount, three QR failures or changes, background color, lens blur, JPEG encoding and an unchanged copy. The starting alerts use ΔE00 of at least 3 in three protected sage patches, a lens sharpness ratio below 0.72 and QR displacement of 12 pixels. Freeze the rules after review, before formal generations. Do not tune thresholds per provider or turn the signals into a single arbitrary aggregate score.

[Draft scoring configuration](protocols/v1/scoring.json) · [Run and archive commands](REPRODUCIBILITY.md)
