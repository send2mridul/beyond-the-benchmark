# Reproduce and extend the benchmark

Use Python 3.14 on the tested Windows setup. From the experiment directory install the pinned dependencies.

```powershell
python -m pip install -r requirements.txt
python experiment.py list-models
python experiment.py validate
python experiment.py preflight
python -m unittest discover -s tests -v
```

From a fresh checkout, load the published pilot image bytes and recalculate evaluation with no API calls. The importer verifies native format, dimensions, SHA-256 and predecessor lineage against the canonical poster. Restored raw images are local. Existing rounds are checked before any use.

```powershell
python experiment.py evaluate --model gpt-image-2
python experiment.py compare --all
python experiment.py resume --model qwen-image-3.5
```

The local default archive is `runs/benchmark/<version>/<track>/<model>/round-NNN/`. Each directory stores intent, native output, metadata, automated evaluation and human review independently. Local request reservations live in a shared SQLite ledger. A request with uncertain status keeps its budget reserved. `resume --live` polls only a recorded WaveSpeed prediction ID. It never resubmits a generation. Synchronous uncertainty requires reconciliation outside the runner.

## Plan execution offline

```powershell
python experiment.py pilot --all
python experiment.py run --model qwen-image-3.5 --protocol v1
python experiment.py run --model gpt-image-2 --protocol v1 --track reversible
```

Live generation requires `--live`. The fixed pilot uses the separate pilot protocol, three per-model limits and a nine-request shared limit. Its command also requires an explicitly checked Google free account and OpenAI prepaid balance with auto-reload off. The existing pilot was conducted with working account credentials held outside Git. Treat the preserved round records as the reproducibility artifact. Repeating the same prompt can yield different images.

The WaveSpeed Nano Banana 2 follow-up uses the same three prompts, a separate archive and a separate three-request ledger capped at $0.30. The registry pins the standard `google/nano-banana-2/edit` endpoint, one 1K portrait output and both search options off. Each inference is preceded by a live quote for the exact payload. Plan it with `python experiment.py pilot --model nano-banana-2-wavespeed`. The optional `--live` flag uses the existing WaveSpeed credit balance. After evaluation, `python experiment.py compare --cohort wavespeed-nano-banana` reads the new sequence alongside saved Qwen and OpenAI rounds. This comparison command makes no provider calls.

Formal generation requires an approved version manifest and explicit local budget authorization matching the exact registry and protocol digests. The draft cannot run live. Preserve the historical commit for each approved protocol. Any future `--authorization` document is local and must include the model slug, `protocol_sha256` (canonical manifest digest), `registry_sha256` (canonical model row digest), and a `budget` object with `maximum`, `cap`, `total_cap` in microdollars, plus `per_model_limit` and `total_limit`.

## Recover and collect evidence locally

A run skips previously verified outputs and stops at an unresolved checkpoint. Keep the archived files and SQLite ledger together when backing up or moving the run. With an existing WaveSpeed job ID, `resume --live` retrieves only that prediction. If the provider outcome is unknown, reconcile it before any further submission.

Formal run sessions write sanitized terminal transcripts. Once all tracks are complete, the runner exports terminal transcript PNGs, comparisons, heatmaps and silent FFmpeg timelapses locally. To rebuild the evidence after an interruption, or inspect completed rounds during the run, use the offline collector. It generates timelapses once every selected model has completed the relevant track. Install FFmpeg on `PATH` or use `--no-timelapses` to collect the remaining evidence first.

```powershell
python experiment.py resume --protocol v1 --model nano-banana-2-wavespeed
python experiment.py collect-evidence --protocol v1
```

## Register a model later

Add a row to [the registry](providers/registry.json) with its unique slug, exact model identifier or snapshot, display name, provider, adapter, credential environment variable, settings and conservative budget fields. Existing transports accept parameters from the registry. A new API family needs its own adapter for one input and one output. Run the selected model only after authorization. Reuse the same protocol files. Prior archives and hashes remain as saved. The offline test adds a fourth mock editor, loads earlier image bytes from a portable archive, runs only the mock and builds a four-model comparison.

For future formal releases the same verified import format can be unpacked under `results/<version>/<track>/` or read from a local run archive using `--archive`. Keep both original and regenerated analysis copies separate. The [pilot archive index](pilot/) records the selected GitHub storage plan.
