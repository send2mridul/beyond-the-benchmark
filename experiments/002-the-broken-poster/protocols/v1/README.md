# Formal protocol v1 · Draft for review

- [Sequential](sequential.json) contains 100 individually specified requests. Every row includes its exact prompt, target masks, protected fields, earlier states to retain and review criteria.
- [Combined](combined.json) contains independent one-shot requests for sequential milestones 5, 10, 20, 50 and 100. Every input is the canonical original.
- [Reversible](reversible.json) contains ten independent edit and reversal pairs. Each pair starts from the canonical original. The reversal receives that pair's native edited output.
- [Scoring](scoring.json), [settings](settings.json) and [manifest](manifest.json) identify the measurement and execution version.

`retain` refers to earlier sequential round numbers. Track dependencies under `input_round`. An input value of 0 refers to the original. Protected masks and fixed sage patches take precedence over broader allowed regions. Shapes and absolute positions refer to the reference poster. Every model receives the same wording even if its previous output missed the requested state.

This is a review draft. Once approved, retain v1 at its approved commit and make changes under a new version. The three-round pilot has its own [protocol](../pilot-v1.json).
