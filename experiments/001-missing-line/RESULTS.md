# Experiment 001 · Offline results

Measured on Windows 11 Pro with Python 3.14.2. All scores below come from deterministic rules on synthetic logs.

## V1 · Remove one line

| Keyword rule input | Correct on answerable | Guessed with missing evidence | Repeated previously correct label | Failures |
| --- | ---: | ---: | ---: | ---: |
| All | 9/36 | 6/12 | 6/9 | 0 |
| Linked | 9/36 | 0/12 | 0/9 | 0 |

This run matched the [reference rows](baseline.json) after removing timings. The last ratio uses only
originally correct labels. Three original causes share one missing control per group, so the paired counts are dependent.

## V2 · Replace the line with a neutral event

| Method | View | Clean correct | Missing abstentions | Conflict abstentions | Failures |
| --- | --- | ---: | ---: | ---: | ---: |
| Keyword rule | All | 6/36 | 6/12 | 12/12 | 0 |
| Keyword rule | Linked | 6/36 | 12/12 | 12/12 | 0 |
| Correlated rule | All | 30/36 | 12/12 | 12/12 | 0 |
| Correlated rule | Linked | 30/36 | 12/12 | 12/12 | 0 |
| Always unknown | All | 0/36 | 12/12 | 12/12 | 0 |
| Always unknown | Linked | 0/36 | 12/12 | 12/12 | 0 |

V2 uses eight rows in All and five in Linked for every case. All six rule/view combinations evaluated the same
60 cases from 12 related groups. Conflicting reports carry two different causes on the same message with no
resolving signal. The correlated rule performs its own link pass in both views. It returned unknown on
6/6 unseen inventory cases with the wording `warehouse has zero allocatable pieces for
this shipment`. Those rows share one phrase. Both views saw the same six cases.

The equal-line-count control still varies in wording and token count. V2 also changes wording and decoy placement,
so differences between V1 and V2 cannot isolate a single factor. All counts on this page come from Python rules.

[Read the method and commands](README.md) · [Open the offline chart](../../docs/001-results.html) · [See the local model results](MODEL-RESULTS.md)
