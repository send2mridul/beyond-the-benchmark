# Reproduce Experiment 002 locally

v2 is a review candidate. The full run remains gated. From the experiment directory, use Python 3.14 on the verified Windows environment. The package versions are pinned in requirements.txt. FFmpeg on PATH is needed for video export.

~~~powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe experiment.py environment
.venv/Scripts/python.exe experiment.py validate
.venv/Scripts/python.exe protocol_review.py check
.venv/Scripts/python.exe -m unittest discover -s tests -v
~~~

You can regenerate prompt Markdown from the canonical JSON and draw masks on the unchanged fixture without credentials.

~~~powershell
.venv/Scripts/python.exe protocol_review.py render
.venv/Scripts/python.exe protocol_review.py masks --out runs/review-masks
.venv/Scripts/python.exe protocol_review.py resize-controls
.venv/Scripts/python.exe experiment.py preflight
.venv/Scripts/python.exe experiment.py controls
~~~

The fixture is the canonical 648 × 1152 PNG. SHA-256 is **469cc0bd11fc71199d6b676cc256b1ef09a5c997141134476c010520775fceea**. The public pilot can be re-evaluated and compared offline following [its reproducibility guide](REPRODUCIBILITY.md). Earlier archives and v1 remain addressable.

## Review and later execution

Use the hash of the published methodology commit and the canonical version manifest. The hashes bind each prompt file, score settings, masks and state-ledger data. The exact three selected provider configurations are digest-pinned. Providers use local environment variables named in the [configuration registry](providers/registry.json). The registry contains variable names and options only. Store credentials outside Git. Use the separate local authorization document described in REPRODUCIBILITY.md only after the account holder signs off on the execution conditions. The draft status rejects live requests independently of credential availability.

For an approved experiment, work serially within the isolated WaveSpeed wallet. The ledger reserves the applicable request maximum before dispatch and checks the provider group and overall limits. On interruption, copy or retain the repository, archived round directories and SQLite ledger together. Run a read-only status check with the same version, model and track. If a known WaveSpeed prediction ID needs recovery, the documented live resume command polls that job only. An unknown billable result requires external reconciliation. Preserve all intents, job markers and error files in the private archive. The command-line workflow reads local state and is independent of chat history.

~~~powershell
.venv/Scripts/python.exe experiment.py run --protocol v2 --model qwen-image-3.5 --track sequential
.venv/Scripts/python.exe experiment.py resume --protocol v2 --model qwen-image-3.5 --track sequential
.venv/Scripts/python.exe experiment.py collect-evidence --protocol v2
~~~

The examples above make no inference requests. The local collector derives versioned snapshots of the latest available data, including per-round metrics and first-failure timelines, comparisons, exact-input heatmaps, blinded sheets and rendered terminal pages. Completed tracks also receive silent timelapses. The reviewer directory omits model names. Keep assignment keys private. The classifier appends new evidence and leaves native image bytes intact. Actual screenshots can be added independently without capturing credentials, balances or billing pages.

Reconcile exact finalized spend separately from token estimates. A private per-track billing-reconciliation.json in the model's archive directory can record actual_cost_usd (a provider-verifiable reconciled number including failed billable attempts), basis and coverage period. Do not insert an exact amount based only on estimates. Keep the source invoices private.

When a model's three tracks are complete, the offline pack-private command can create a local ZIP with native files, hash manifests and sanitized round records. Write it under ignored runs/ or outside the repository. This does not create a GitHub Release. Check publication terms and image licensing separately before any upload.

~~~powershell
.venv/Scripts/python.exe experiment.py pack-private --protocol v2 --model qwen-image-3.5 --out runs/private-release-candidates
~~~

## Fourth model and reproducibility

Create a registry row using the documented schema and the same prompt, fixture, native lineage and scoring policy. A later cohort version pins its model ID, configuration digest and independent budget. Preserve the historical archives and use the offline comparator to add an archived model without rerunning the earlier models. This v2 cohort is fixed to three routes.
