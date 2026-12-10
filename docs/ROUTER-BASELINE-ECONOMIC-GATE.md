> **Evidence record — not current instructions.** Dated observations, CI status, limitations and former next steps are preserved for provenance. See [RMH research plan](RMH-RESEARCH.md) and [economic gate](ECONOMIC-ELIMINATION-GATE.md) for current decisions.

# Router baseline economic gate

2026-12-09. Published evidence and arithmetic only. No new benchmark, paid API, training or merge. Pi is not a mandatory baseline. Compare against fixed models and simple policies on identical tasks and provider-eligible pools.

## RouteMatrix
https://arxiv.org/html/2612.09311v1 (Dec 6). 28 routers, 19 model pools, repeated train/test splits, OpenHands SWE and Harbor mini-swe TB2, vendor cache pricing. Task-level predictive policies evaluated using existing real agent outcomes; not live routed execution. Routers optimized without cost weights. Aggregate loss versus best fixed does not imply every individual router loses. Selected Table 2 entries (resolution %, USD/task, derived CPA):

| Pool | Fixed | Router | Fixed CPA | Router CPA |
|---|---|---|---:|---:|
| SWE OpenAI | 78%, .21 | RouteFM 79%, .25 | .26923 | .31646 |
| SWE frontier | 77%, .59 | EloRouter 78%, .30 | .76623 | .38462 |
| TB2 OpenAI | 82%, .09 | SaveRouter 83%, .10 | .10976 | .12048 |
| TB2 open-weight | 84%, .49 | SW 84%, .48 | .58333 | .57143 |

Rounded aggregate inputs; no significance or universal dominance claim. In OpenAI-only selected comparisons, routing increases CPA ~17.5% and ~9.8%; frontier EloRouter reduces ~49.8%. Model-pool dependence is a central gate. Require comparison to every fixed Pareto baseline and cost-matched random mixture; don't select router solely by accuracy. Authors state code and runs released; actual archive and tests not independently inspected here.

## AMD/NTU timeout cascades
https://arxiv.org/html/2611.24324v1 sections IV-F to V-E, table I. Trace-driven simulation, one run/model/task, exclusive GPU allocation proxy, no amortization of concurrent GPU work. Large fixed 71.2%; best timeout cascade 73.4%, GPU hours -16.4%; oracle-style router 73.4%, GPU hours -17.9%. Relative CPA .836*.712/.734=.810943 vs .821*.712/.734=.796392. Additional oracle benefit ~1.8% relative to cascade CPA. Sequential latency baseline 41.6min, 30-min timeout 65.5min, 120-min timeout 84.5min; these timings are not asserted to correspond to best CPA point. Restart from scratch. Oracle uses unavailable-at-runtime difficulty information; success labels and retrospective policy assumptions must not be treated as deployed verification. API transfer unknown. Mandatory inexpensive comparator for future research, not selected architecture.

## LangChain production predictive routing
https://www.langchain.com/blog/how-to-build-a-model-router-in-the-harness (Oct 1), 973 threads randomized A/B. Fixed GPT-6 Astra vs router tiers GLM-5.3 Flash, GPT-5.6 Sol, GPT-6 Astra. Merged PR/thread 27.3% vs 29.2%, p=.49; mean cost -42%, median $2.61 -> $.94. Derived cost per merged PR ratio .58*.273/.292=.54226 (-45.77%), conditional on reported mean scope and rounded values. PR merge proxy, not binary correctness; non-significance not equivalence. Fast-only arm terminated early, no conclusive comparison to balanced fixed. Jev classifier, once per thread, no mid-thread routing. https://github.com/langchain-ai/open-swe/blob/main/docs/CUSTOMIZATION.md describes policy and stable hash A/B assignment. No raw data, pinned source, tests or CI verified here. Multi-provider experiment does not prove single-provider economics.

## Unified cascade routing reference
https://proceedings.mlr.press/v267/dekoninck25a.html and https://github.com/eth-sri/cascade-routing : ICML 2025 theoretical unification and implementation; README describes selection API and hyperparameter strategy, requires fitting quality/cost estimators using training outcomes. Not a coding-agent CPA result; no pretrained compatible artifacts or CI established. Research reference only.

## Decision gate
Do not promote complex learned task-only routing on generic leaderboard scores. Keep predictive routing, deterministic budget/timeout cascade, execution-conditioned routing and verification-gated cascade active. Require pool-specific paired cost and binary success, overhead, latency and uncertainty; no arbitrary minimum resolution. No winner or universal elimination. Prior commit cc02a135703d4344c7698ccb1347abaa4d2d3713 PR workflow 48438465310 reported success; new commit CI and local canonical checks not verified. Repository instructions and required docs read. No readiness claim.