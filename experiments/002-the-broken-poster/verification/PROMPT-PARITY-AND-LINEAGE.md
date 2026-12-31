
# Experiment 002 · Prompt parity and input lineage

Audit of the completed frozen v2 benchmark at commit 9e1cd4fa7083ac3b397e0964e1a6ec7f8fa3df8a.

## Result

| Track | Three-route slots with exact prompt equality | Mismatched slots | Matched request records | Matched input lineage | Historical wire bodies unavailable |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sequential | 100/100 | 0 | 300/300 | 300/300 | 300 |
| Combined | 5/5 | 0 | 15/15 | 15/15 | 15 |
| Reversible | 20/20 | 0 | 60/60 | 60/60 | 60 |
| **Total** | **125/125** | **0** | **375/375** | **375/375** | **375** |

Zero records were unverifiable at the archived intent/completion level. All 375 pre-dispatch terminal log entries also match the archived strings exactly. The original serialized HTTP bodies were unavailable for all 375. A separate **375/375** offline replay matched the prompt field and image bytes at the client serialization boundary. This audit establishes recorded client parity and later serializer behavior. The historical HTTP bodies and provider-side handling remain unobserved.

## What was checked

- Read the prompt and input hash independently from each archived intent and completed record. Compared both to the frozen round and checked the protocol and route configuration digests. Computed SHA-256 over the exact UTF-8 prompt value, retaining spaces, punctuation and line breaks, with no trimming, Unicode normalization, BOM or added final newline. Compared corresponding hashes across all three routes. JSON and multipart framing conventions are transport details.
- Confirmed the same model-local round order and source dependency for every route and track. The archived request-start and save timestamps were monotonic for each track within each route. Compared the saved native bytes and dimensions against recorded output hashes. Compared each expected input's actual bytes and size against both stored input records.
- Confirmed the common preservation instruction occurs exactly once as the suffix of every prompt. In JSON the backslashes and quoting syntax are serialization. The parsed text value is the unit compared. See the exact prompt collection and 375-row hash ledger. [Exact protocol prompts](../protocols/v2/PROMPTS.md) · [Request hash and lineage CSV](prompt-lineage.csv) · [Machine-readable counts](prompt-lineage-summary.json)

> Preserve the layout, every printed word and number, the arrow, and the working QR code including its white border. Preserve the clear sage reference areas at the top corners, far left of the upper sky, left of the time, and to the right of the QR. Keep all other established details.

The shared canonical source SHA-256 is **469cc0bd11fc71199d6b676cc256b1ef09a5c997141134476c010520775fceea**. It is the input for 48 starts: the first sequential input on each route, 15 combined inputs and 30 reversible forward inputs. The 297 later sequential inputs use the byte-identical preceding native output from the same model. All 30 reverse inputs use their own forward image. No source hashes differ where the protocol requires the same image. Across models the later sequential inputs diverge as expected when earlier native outputs differ.

## Route-specific serialization

| Route | What offline preparation verified | Prompt expansion |
| --- | --- | --- |
| WaveSpeedAI Qwen-Image-3.5 | Original prompt as the JSON prompt field and exact archived input bytes at the upload boundary. The client also sends one reference URL and route options including consistent editing, background auto and Base64 output. | The documented enable_prompt_expansion switch was set false. No client rewrite was applied. |
| WaveSpeedAI Nano Banana 2 | Original prompt as the JSON prompt field and exact archived input bytes at upload. One reference image. Web and image search are set false. | No prompt-expansion option is exposed in the documented request schema. Search switches control search. No client rewrite was applied. |
| OpenAI GPT Image 2 | Original prompt as the UTF-8 multipart prompt field and one unmodified image part. The request includes model, size, output count, quality and format. | The edits schema exposes no client prompt-expansion switch. No client rewrite was applied. OpenAI documents that GPT image responses do not return a revised prompt field. |

The audit intercepted fully prepared requests inside the HTTP client before any network activity. The original route's adapter and serializer handled every archived prompt and native input. Every primary body and WaveSpeed quote prompt matched at the decoded string boundary. Mock URLs, mock responses and synthetic credentials stayed in memory. The historical archive contains intent and completed records, with WaveSpeed job and quote evidence, but no original wire capture or provider prompt echo. The replay cannot tell us whether a provider performed internal rewriting, moderation, image normalization or other processing. The edit region masks were for evaluation and were not sent to the providers. [WaveSpeed Qwen request schema](https://wavespeed.ai/models/alibaba/qwen-image-3.5/edit) · [WaveSpeed Nano request schema](https://wavespeed.ai/models/google/nano-banana-2/edit) · [OpenAI Images API](https://developers.openai.com/api/reference/resources/images)

[Offline audit code](audit_requests.py). With the private archive available, run it from the experiment directory using the [reproduction instructions](../REPRODUCE-RESULTS.md).
