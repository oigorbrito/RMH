# Economic elimination gate — 2026-12-10

## Scope and decision
No provider, model or harness is mandatory. Prefer a single provider and minimal integration if economically sufficient. Compare fixed execution, identical retry, model-only switch, harness-only switch and joint switch on matched tasks. Complexity is justified only by incremental value. No fork, session migration, extra classifier or third stage is required a priori. Use external data before paid benchmarks. No merge authorized.

## Recomputed paired evidence
Source: https://github.com/KonghaYao/frontier-harness-eval/blob/main/results/eval-data.json ; historical source blob and eligibility in PAIRED-HARNESS-CASCADE-REPLAY.md. Re-fetched and calculated all 20 ordered pairs among five complete-cost harnesses, Kimi K3, 30 tasks. One attempt per cell; no identical-retry control. Oracle triggers clean restart only after known failure; no new inference. Costs are first-cold USD proxy.

For initial total C, successes S, added cost K, recovered tasks G and overhead H, cascade beats initial CPA iff K+H < G*C/S. For a fixed comparator with CPA B and resolution R, require S+G >= R and H <= B*(S+G)-C-K. These are deterministic replay inequalities, not statistical guarantees. An oracle-failure policy is not necessarily globally optimal: selective escalation could outperform it.

| Pair | Recovered | Extra USD | CPA | Overhead ceiling vs initial USD total |
|---|---:|---:|---:|---:|
| Codex -> Pi |2|23.808|4.235|-16.872|
| Codex -> Oh My Pi |2|49.009|5.381|-42.073|
| Codex -> KimiCode |2|21.233|4.118|-14.297|
| Codex -> Exo |2|6.281|3.438|0.656|
| Pi -> Codex |4|57.948|4.625|-48.217|
| Pi -> Oh My Pi |4|72.572|5.289|-62.840|
| Pi -> KimiCode |2|47.138|4.547|-42.272|
| Pi -> Exo |2|10.000|2.690|-5.134|
| Oh My Pi -> Codex |5|56.810|6.249|-33.082|
| Oh My Pi -> Pi |5|29.393|5.003|-5.666|
| Oh My Pi -> KimiCode |4|50.528|6.248|-30.614|
| Oh My Pi -> Exo |1|11.884|5.142|-7.138|
| KimiCode -> Codex |5|45.608|4.891|-27.372|
| KimiCode -> Pi |3|27.794|4.490|-16.853|
| KimiCode -> Oh My Pi |4|45.201|5.105|-30.613|
| KimiCode -> Exo |2|10.054|3.792|-2.760|
| Exo -> Codex |6|66.657|3.790|-60.386|
| Exo -> Pi |4|41.962|2.934|-37.781|
| Exo -> Oh My Pi |2|77.308|5.224|-75.217|
| Exo -> KimiCode |3|58.721|3.971|-55.585|

Only 1/20 reduces initial CPA under this particular policy: Codex -> Exo, 20 to 22 successes, CPA 3.4683 to 3.4385, overhead ceiling 0.02187/task. This is not a population probability or proof against intelligent switching. Pi -> Exo matches Codex fixed's 20 successes at CPA 2.6897 vs 3.4683 (22.45% lower), ceiling 15.57285 total vs Codex. Compare fixed alternatives, not only first stage.

## Model-only evidence, same-provider examples
Source PAIRED-CASCADE-REPLAY.md, 500 SWE-bench Verified tasks each, mini-SWE-agent v2.0.0. Haiku 4.5 -> Opus 4.5: 395 successes vs 384 Opus fixed, CPA 0.859164 vs 0.981651, overhead ceiling about 0.09677/task vs Opus. GPT-5 mini -> GPT-5.2: 383 vs 364, CPA 0.41395 vs 0.65050, ceiling about 0.18119/task. These use historical observed tariffs, not equal per-provider prices; do not compare effect sizes directly with the Kimi harness study. No measured classifier performance implied. Under equal price assumption, reprice input/cache/output token counts; equal token tariffs do not imply equal cost per attempt.

## Integration evidence and exclusions
https://github.com/frontier-harness-eval/eval/tree/release/v1.1 : inspected README, adapters/command_agent.py (91 lines including blanks/comments, blob 363ca4be3564eb3fe707461dacf4fea8d9ee7c97), scripts/run_baseten_eval.py (107 lines), suites/baseten-eval.json (837 lines). 10 native Harbor agents, 12 command-adapter configs. Generic adapter relies on Harbor and execution environment; installation, config and launch, not mid-run migration. Lines alone do not measure dependency or maintenance cost. Avoid mandatory forks; prefer external interfaces. Alma/Exo source archives absent from suite repository, so exact reproduction is conditional. No definitive harness exclusion based solely on LOC or aggregate ranking.

FrontierHarness v1.1 report https://frontierharness.org/leaderboard/v1.1/ and user-supplied Runta article: 22 configs x 5 models x 62 tasks x 4 attempts = 27,280. 110 fixed + 110 retries + 440 model switches + 2310 harness switches + 9240 joint switches = 12,210 two-stage-or-shorter policies. Four repeats useful for retry control. Report aggregate DeepSeek Flash OpenCode v1 61.3% / CPA .177; mini-SWE 64.9% / .219; ZCode 69% / .222. Approximately ±10pp cell CI; no significance or complementarity claim. Per-task cost and CPA Pareto frontiers differ; do not conflate. Raw v1.1 results not recovered; not a project blocker. No invented overlap, independent-failure assumption or cross-benchmark gain addition.

## Next gate
Seek matched repeats from any suitable public source (not mandatory v1.1). Evaluate identical retry and selective escalation against all fixed and cascade controls, with task-cluster bootstrap and held-out policy selection where available. For a candidate action with expected incremental success probability q, incremental cost k, compare k/q to marginal acceptable cost per additional success; include decision overhead and risk of losing existing successes. Report resolution, CPA, paired uncertainty, integration cost, and sensitivity to prices. Do not select definitive architecture until evidence supports incremental benefit. No API paid, training, new benchmark, or merge in this audit.
