
# Experiment 002 · Reproduce the released evidence

Run from this experiment directory. The frozen method is pinned to commit **9e1cd4fa7083ac3b397e0964e1a6ec7f8fa3df8a**. The canonical 648 × 1152 PNG has SHA-256 **469cc0bd11fc71199d6b676cc256b1ef09a5c997141134476c010520775fceea**. The release contains all 125 exact v2 prompts, 375 prompt and lineage records, and 125 sanitized direct-OpenAI measurements with six native milestone files.

## Verify the release without API access

~~~powershell
python verification/verify_public.py
~~~

This command uses the Python standard library and verifies the hashes and links between frozen prompts, recorded lineage, the published standalone record and the selected milestone files. It recomputes the released statistics from those records.

The study used Python 3.14 on Windows. To check the frozen protocol and rerun both native QR readers on the selected images, install the pinned local evaluation dependencies:

~~~powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe protocol_review.py check
.venv/Scripts/python.exe verification/verify_public.py --decode-milestones
~~~

The decode pass reads the local PNGs and checks the original destination string. It does not fetch the destination. [Evaluation code](evaluation/) · [Scoring and error definitions](SCORING.md) · [Sanitized standalone results](results/v2/)

## Inspect the recorded prompt and image lineage

The public audit has hashes for all three routes. To reconcile those hashes with the original intents, results and native files, supply the separately retained archive root containing the sequential, combined-edits and reversible-edits directories. The transcript check runs when the terminal records are present.

~~~powershell
.venv/Scripts/python.exe verification/audit_requests.py --archive /path/to/private-v2-archive --out runs/recomputed-audit
~~~

The client prepares JSON or multipart bodies and an offline stub intercepts the send operation. The audit uses synthetic values in memory and never sends the bodies. The narrower public package intentionally holds six native milestones. Evaluating all 375 images requires access to the complete native archive. [Audit scope and counts](verification/PROMPT-PARITY-AND-LINEAGE.md)

## Add a future model

1. Create a new protocol cohort and preserve the historical v2 prompts, masks and settings.
2. Add a configuration row to the [registry](providers/registry.json) with a unique slug, exact endpoint or snapshot, adapter, output settings, and a **name** for its local credential variable. Use [.env.example](.env.example) as a variable-name reference. The client reads the local environment. A provider with a new API shape needs an adapter conforming to one input and one output.
3. Run the existing offline tests with Python's unittest discovery. Use fixtures to verify prompt UTF-8 parity, native input lineage, resolution, decoded destination and checkpoint handling before spending credits. Keep provider credentials, native runs and billing records local.
4. Record per-track constraints and permit any live run only after the separate benchmark and budget review. Document changes to configuration, costs or applicable terms. Use the same source, prompts and metrics wherever the route supports them, and record departures.

[Historical runner and authorization model](REPRODUCIBILITY.md) · [Versioned v2 files](protocols/v2/) · [Configuration and provider adapters](providers/)
