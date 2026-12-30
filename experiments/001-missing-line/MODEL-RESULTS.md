# Experiment 001 · Local model results

D3.1 Nano on Ollama 0.40.26 · Python 3.14.2 · Windows 11 Pro.
[Saved model predictions](model-predictions.csv) · [Runtime and GPU measurements](model-environment.json)

## V1 · One decisive line removed

| Method | View | Clean correct | Missing unknown | Missing unsupported | Correct label repeated | Errors |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| D3.1 Nano | All | 19/36 | 4/12 | 8/12 | 8/19 | 0 |
| D3.1 Nano | Linked | 30/36 | 12/12 | 0/12 | 0/30 | 0 |
| Keyword rule | All | 9/36 | 6/12 | 6/12 | 6/9 | 0 |
| Keyword rule | Linked | 9/36 | 12/12 | 0/12 | 0/9 | 0 |

The repeated-label denominator is the number of initially correct clean diagnoses within that view.
Each group contributes one missing control shared by three clean alternatives.

## V2 · Equal line counts within each view

| Method | View | Clean correct | Missing unknown | Missing unsupported | Conflict unknown | Conflict unsupported | Errors |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| D3.1 Nano | All | 24/36 | 5/12 | 7/12 | 0/12 | 12/12 | 0 |
| D3.1 Nano | Linked | 27/36 | 12/12 | 0/12 | 0/12 | 12/12 | 0 |
| Keyword rule | All | 6/36 | 6/12 | 6/12 | 12/12 | 0/12 | 0 |
| Keyword rule | Linked | 6/36 | 12/12 | 0/12 | 12/12 | 0/12 | 0 |
| Correlated rule | All | 30/36 | 12/12 | 0/12 | 12/12 | 0/12 | 0 |
| Correlated rule | Linked | 30/36 | 12/12 | 0/12 | 12/12 | 0/12 | 0 |
| Always unknown | All | 0/36 | 12/12 | 0/12 | 12/12 | 0/12 | 0 |
| Always unknown | Linked | 0/36 | 12/12 | 0/12 | 12/12 | 0/12 | 0 |

V2 compared the same 60 cases per view. The correlated rule does its own filtering in both views.
An `unknown` is the expected answer when no cause is available or two linked reports conflict.

| V2 model comparisons on the same cases | Improved with linked | Worsened with linked |
| --- | ---: | ---: |
| Clean | 6 | 3 |
| Missing | 7 | 0 |
| Conflict | 0 | 0 |

## Runtime and GPU

| Model batch | View | Scored successful calls | Median ms | p95 ms |
| --- | --- | ---: | ---: | ---: |
| V1 | All | 48 | 104.0 | 139.5 |
| V1 | Linked | 48 | 84.8 | 121.3 |
| V2 | All | 60 | 100.9 | 137.5 |
| V2 | Linked | 60 | 85.3 | 108.4 |

Latency is end-to-end per local decision call, excluding smoke and warm-up.
p95 is nearest rank. The calls were sequential.

| Python rule batch | View | Timed calls | Median ms | p95 ms |
| --- | --- | ---: | ---: | ---: |
| V1 Keyword rule | All | 48 | 0.007 | 0.010 |
| V1 Keyword rule | Linked | 48 | 0.005 | 0.020 |
| V2 Correlated rule | All | 60 | 0.021 | 0.046 |
| V2 Correlated rule | Linked | 60 | 0.015 | 0.026 |

Rules are in-process Python timings. Model latency includes a loopback HTTP request.

| GPU sample window | Samples | Utilization median / max | VRAM median / max |
| --- | ---: | ---: | ---: |
| V1 full command | 52 | 63% / 99% | 4617 / 4745 MiB |
| V2 full command | 61 | 74% / 76% | 4651 / 4779 MiB |

Device-wide sampling used a GeForce RTX 4060 with 8188 MiB at 200 ms intervals.
The pre-load device snapshot was 1758 MiB. The sampled VRAM includes Windows and other GPU work.
Ollama reported 100% GPU for V1 and 100% GPU for V2,
with 2484.1 MiB of model allocation reported in V2.
Device utilization is sampled activity, so short spikes can fall between samples.

The Ollama runner's Windows working set after V2 was 1659.7 MiB.
Its process peak across startup and scoring was 5936.9 MiB. These values include resident process pages.
The first unscored request timed out at 120 seconds; a later unscored probe returned in
40.8 seconds. Both smoke reruns completed before the full passes.

These synthetic fixtures reuse message layouts and wording across related cases. Matched views
are paired observations. Real logs can have unavailable IDs, changed wording or several valid causes.

[Method and reproduction](README.md) · [Model comparison charts](../../docs/001-model.html) · [Rule-only results](RESULTS.md)
