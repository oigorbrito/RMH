> **Evidence record — not current instructions.** The observations, dated CI status, limitations and former next steps below are preserved for provenance. For the sole current direction and updated status, see [RMH research plan](RMH-RESEARCH.md) and [economic gate](ECONOMIC-ELIMINATION-GATE.md).

# Paired cascade replay
Source tree https://github.com/SWE-bench/experiments/tree/main/evaluation/verified ; tree fcc2f1f12f0299b330de3e18688bfa29a0a902c5 previously enumerated. Read eight 20260217_mini-v2.0.0_* per_instance_details.json files via raw GitHub. Join by task ID; 500 matched tasks per pair. Cost = sum first attempt plus second independent attempt only where first resolved=false. Success = union. Perfect failure oracle, not deployable policy, no verifier cost, no context reuse, no new inference.
| First | Second | Both | First only | Second only | Neither | Replay USD | CPA |
|---|---|---:|---:|---:|---:|---:|---:|
| Haiku 4.5 high | Sonnet 4.5 high |320|13|37|130|305.5534561|.825820|
| Haiku 4.5 high | Opus 4.5 high |322|11|62|105|339.3698023|.859164|
| GPT-5 mini | GPT-5.2 high |262|19|102|117|158.5429545|.413950|
| MiniMax M2.5 high | Kimi K2.5 high |338|41|16|105|61.427446062|.155513|
| MiniMax M2.5 high | Gemini 3 Flash high |351|28|28|93|87.861709622|.215876|
Verifier overhead ceiling to retain CPA advantage over fixed second at perfect detection: Haiku/Opus (395*376.9539985/384-339.3698023)/500 = approximately .09677 USD/task; GPT mini/GPT5.2 (383*236.78350885/364-158.5429545)/500 = approximately .18119 USD/task. False positives/negatives and correlated errors can reduce advantage. No claim of current pricing or transfer to Pi/Luna/Haiku5.5.
Next: investigate deployable failure detection and independent verification projects; continue harness discovery. No new operational tests, training, paid inference or merge.
