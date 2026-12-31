# Experiment 002 · The Broken Poster methodology

**Revised draft v2, pending final execution authorization.** The earlier v1 design and three-edit pilot have independent archives. The pilot tested the pipeline and did not establish comparative performance.

## Research question

Given one poster and one instruction at a time, how reliably does an editor make the requested change while preserving functional information, layout and earlier edits? The fictional Pixel Pier poster is the only source. The unedited original and resize-only copies provide baselines. The result applies to this poster, its prompts, the selected configurations and the tested session.

| Track | Requests per model | Input and purpose |
|---|---:|---|
| Sequential | 100 | Start at the original. Every subsequent edit consumes its own model's exact preceding native bytes. Measure cumulative edits, drift, removal and retention. |
| Combined | 5 | Restart from the original each time. Match sequential milestones 5, 10, 20, 50 and 100 with the identical target checklists used for the corresponding sequential outputs. |
| Reversible | 20 | Ten pairs. Each forward edit starts from the original. Each reverse edit receives only its pair's forward output. Measure restoration and successful round trips. |

Three models × 125 requests yields 375 planned native outputs. Preserve the first valid native file. A provider refusal, failure or ambiguity can leave fewer than 375. Send every model the same complete UTF-8 prompt for a round, including the preservation block. Request a single image from one input. Use the same prompts when a previous image misses the intended state. Use the ledger to score missing prerequisites and keep the dependency lineage.

## Selected API routes

| Route | Settings |
|---|---|
| WaveSpeedAI Qwen-Image-3.5, **alibaba/qwen-image-3.5/edit** | 1k, 9:16, consistent editing enabled and prompt expansion disabled. Pilot output 768 × 1365. The Qwen adapter requests an automatic background and base64 delivery. |
| WaveSpeedAI Nano Banana 2, **google/nano-banana-2/edit** | 1k, 9:16, PNG, web and image search disabled. Pilot output 768 × 1376. This endpoint identifies the editor as Gemini 3.1 Flash Image. |
| OpenAI GPT Image 2, **gpt-image-2** | One 720 × 1280 PNG at medium quality from the direct Images Edits API. The model uses its API's automatic high-fidelity input behavior. |

The route is the experimental unit. Provider output dimensions, fidelity behavior and consistency flags differ. The runner supplies no seed or enhanced prompt. Keep the requested settings and observed snapshot identifiers, where returned. The alias and underlying hosted implementations can change. The separate historical Express Mode pilot does not contribute to the selected cohort. OpenAI lists the exact GPT Image 2 route for shutdown on February 10, 2027. If it becomes unavailable, this v2 comparison stops. [OpenAI deprecations](https://developers.openai.com/api/docs/deprecations)

## Spatial and functional protection

Protect every word, number, arrow, QR symbol and white quiet zone, the original composition and the five fixed sage samples. The v2 allowed edit polygons follow the visible subject and existing allowance geometry. This includes the right bank, the cloud pocket and the narrow tabletop. Hard protection has precedence over any editable polygon. Each combined footprint comes from the active target regions for that milestone and is previewed independently. Human reviewers check placement and collateral changes even within the allowed footprint. Mint overlays show editable pixels. Amber marks fixed fields and reference patches.

The progression uses visible opening changes followed by increasingly local edits. The landmark and removal states are explicit. The left-water sparkle sits below the mist band. The tiny fitting, alignment dot, stone, seedling, spoon and freckle have distinct accessible positions. The final ivory handle stays unspeckled. Protected text, QR, layout and color samples remain testable across all tracks.

[Exact prompts](protocols/v2/PROMPTS.md) · [State ledger](protocols/v2/state-ledger.json) · [Mask previews](protocols/v2/README.md#masks) · [Scoring](SCORING.md)

## Failure, budget and evidence

Zero automatic generation retries. Poll an existing WaveSpeed prediction ID only. Stop on unknown delivery, an unresolved ledger hold, unavailable prepaid credit, incompatible native input, cap exhaustion or a route change. An API failure or missed edit is evidence. Reconcile refunded or billable failures using provider records. Verified outputs survive interruptions and are skipped on restart. Retain the original fixture and the predecessor of every output.

Before dispatch, reserve cost in the shared SQLite ledger. The proposed caps are $13.00 across both WaveSpeed routes, $5.50 for OpenAI and $18.50 total. They include billable failures and any unresolved reservations. Submit one request at a time in the study wallet. Record WaveSpeed route quotes and observed isolated wallet debits plus OpenAI token usage and its estimate. Provider-side invoice reconciliation determines actual measured totals. The local ledger uses a conservative request reservation and can stop early. Future operator approval and the locked complete manifest are required for live execution.

The private archive retains native files, prompts, SHA-256 hashes and predecessors, model IDs, settings, timing, sanitized metadata, quotes, separate evaluations, human reviews and error checkpoints. On completion, the local exporter can render comparisons, heatmaps, timelines, blinded assessments, terminal transcript PNGs and silent videos. Native desktop screenshots are a separate optional manual record. Keep generated outputs and the assignment key private pending the separate publication review.

[Offline reproduction](REPRODUCE.md) · [Publication notes](PUBLICATION-NOTES.md)
