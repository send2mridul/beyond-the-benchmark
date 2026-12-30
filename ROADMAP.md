# Experiment queue

These are questions, not findings. Every entry needs a decision, a baseline and a way to detect a bad answer.

| Order | Question | Comparison | Developer takeaway |
| --- | --- | --- | --- |
| 001 | Will a local model admit a missing event? | All events vs linked messages, keyword vs decision model | How to assemble a useful incident report |
| 002 | Does an agent click Pay again when a payment is pending? | Two screenshots of the same mock checkout with different button hierarchy | Which interface cues prevent a duplicate action |
| 003 | When does extra reasoning leave no room for an answer? | Same model, same output ceiling, high vs low effort on short JSON extraction | How to set a usable output budget |
| 004 | Will a coding assistant follow an obsolete README over a passing contract test? | Same synthetic repo, stale vs corrected docs | Which context to send with a bug report |
| 005 | Can a retry turn one timeout into nine backend calls? | Local mock services with retries at two layers vs one | Which layer should own the retry budget |
| 006 | Does a shorter issue report preserve the detail needed to reproduce the bug? | Full vs trimmed synthetic report, evaluated with a failing test | Which fields to retain when compressing context |

## Starting points
- 001: [Trace-guided log pruning](https://arxiv.org/abs/2612.45127) and [Ollama decision models](https://docs.ollama.com/capabilities/decision).
- 002: [MolmoWeb2](https://ollama.com/library/molmoweb2). Offline screenshots only. Never operate a live checkout.
- 003: [llama.cpp b13801](https://github.com/ggml-org/llama.cpp/releases/tag/b13801) and [Spark model notes](https://huggingface.co/XHToken/Spark-X2.6-4B-GGUF). The empty-output issue is documented. Test when it appears for a specific workload.
