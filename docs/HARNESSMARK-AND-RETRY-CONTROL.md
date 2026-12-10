> **Evidence record — not current instructions.** The observations, dated CI status, limitations and former next steps below are preserved for provenance. For the sole current direction and updated status, see [RMH research plan](RMH-RESEARCH.md) and [economic gate](ECONOMIC-ELIMINATION-GATE.md).

# HarnessMark and retry control

2026-12-09. Published aggregate matrix: https://fariszr.com/benchmarks/ (Nov 29, audited Dec 1). 560 trials, 10 DeepSWE v1.1 tasks, four harnesses and six models. Three repeats for DeepSeek, GLM, Luna, Sol; one for Haiku and Opus. Authors recommend within-model comparisons. Different hosting, effort and concurrency confound cross-model inference. Costs API-equivalent, some incomplete usage, excludes superseded attempts. No new inference.

Each cell: resolution percent / published CPA USD.

| Model | Claude Code | Codex | OpenCode V2 | Pi |
|---|---|---|---|---|
| DeepSeek V4.1 Flash |56.7/.41|43.3/.40|80/.22|76.7/.19|
| GLM-5.3 Flash |60/2.15|73.3/1.52|60/1.66|63.3/1.49|
| GPT-6 Luna |23.3/4.04|33.3/.99|63.3/.72|56.7/.71|
| GPT-6.2 Sol |80/3.57|76.7/2.10|80/1.85|83.3/1.64|
| Haiku 5.5 |60/3.93|50/6.61|30/10.79|40/7.01|
| Opus 5.5 |60/6.02|60/6.70|70/6.12|60/6.62|

Per-trial JSON public URL https://fariszr.com/benchmarks/data/harnessmark-2026-11.json . Web retrieved manifest but not full trial payload; curl DNS failure and container download failed. No joint cascade replay calculated. Harness Leaderboard alternative https://huggingface.co/buckets/harness-hub/harness-leaderboard/tree/results has per-cell CSV and aggregate gzip, version 0.1.16, 111993 trials. No full file retrieved this pass.

## Repeated attempt control
Latitude source https://github.com/latitude-dev/coding-agent-benchmark/blob/main/results/results.jsonl blob c8dadddf750e9068ca4aa5aa53935bc799db5792. Group by model/task/trial; restrict to 18 keys with >=2 rows for all eight previously eligible models; take first two chronological finishedAt records. Same-model restart oracle: charge first attempt and second only if first fails; count union of successes. All seven models except Fable solved 18/18 on first attempt, so zero retries. Fable fixed 2/18, total $1.16653, CPA .583265; retry 16/18, total $3.85788, CPA .2411175, 16 escalations. Luna fixed 18/18, total $.1644406, CPA .00913559. No causal retry claim: duplicate rows may reflect changed conditions; same key not necessarily identical task version. No significance claim or generalization to harder tasks. This is a descriptive negative control, not a joint cascade result.

No architecture selected, no training, paid API or merge. Required RMH docs read. Canonical tests and new CI not verified.
## Independent intensive replication — 2026-12-10
Source https://github.com/earino/identical-runs-different-results ; paper https://arxiv.org/abs/2609.33812 . README and committed analysis outputs inspected, not re-executed. Study1 116 runs, Study2 312 (six pairings x52), Study3 156 (three x52); total 584. Single airline ML optimization task, independent holdout AUC, not binary coding resolution. Study2 best-of-k median .7412/.7493/.7526/.7548 at k=1/3/5/10; gain k1->3 .0081 with reported 95% interval .0063–.0098. GLM-5.3 Flash one .7385, best-of-three .7473; GLM-5.3 one .7482, best-of-three .7564. Compliant yields 150/156 and 144/156. Mean list-price run estimates excluding cache discounts and reasoning: Pi Flash .45, Pi GLM-5.3 8.61; OpenCode .58/9.13; Hermes .83/10.67. Three Flash attempts thus estimated 1.35/1.74/2.49 vs one strong 8.61/9.13/10.67 within respective harnesses; aggregate AUC comparison does not establish equivalent quality per harness. Selection uses evaluation score, holdout withheld; contamination and limited task diversity constrain generalization. Source outputs tables8_13_yield_and_cost.txt blob 8de222fd8aa3257954a44da530bb24838d5a39ed, table17_best_of_k_by_pairing.txt blob 2a45623a0f2740215f253d068ef7bd2ca1e6c5a1. No binary CPA or deployment claim. Repetition must remain a control; no architecture selected.
