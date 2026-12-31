# Experiment 002 · Revised draft v2

This is the proposed immutable review candidate. Full execution requires separate authorization. Archived v1 and pilot prompts remain intact.

- [All 125 exact prompts with targets and inputs](PROMPTS.md)
- [Before-and-after prompt changelog](CHANGELOG.md)
- [Machine-readable manifest and integrity hashes](manifest.json)
- [100 sequential rounds](sequential.json) · [5 combined rounds](combined.json) · [10 reversible pairs](reversible.json)
- [Target state transitions and combined checklists](state-ledger.json)
- [Scoring parameters](scoring.json) · [Route and budget settings](settings.json)

Each track JSON contains the exact full text sent to all selected API routes. The state ledger records the target, previous change, introduction, modification or restoration and the last round for which that specific state is expected. Its five milestone sections are the shared target criteria for the sequential and combined results. The canonical prompt Markdown is generated with protocol_review.py.

## Masks

[Scope data](masks.json) · [Sequential rounds 37–62](overlays/sequential-a.png) · [Sequential rounds 64–99](overlays/sequential-b.png) · [All 5 combined footprints](overlays/combined.png)

![Allowed regions for the five combined milestones](overlays/combined.png)

Mint shows the edit allowance. Amber marks the printed fields, QR and quiet zone, arrow and fixed sage patches. Outside the mint masks, inspect erosion, drift, swaps and displacement. Within an allowance, human review still checks the exact requested object and neighboring details.
