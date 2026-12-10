# Economic elimination gate — 2026-12-10

## Scope and decision
No provider, model or harness is mandatory. Prefer a single provider and minimal integration if economically sufficient. Compare fixed execution, identical retry, model-only switch, harness-only switch and joint switch on matched tasks. Complexity is justified only by incremental value. No fork, session migration, extra classifier or third stage is required a priori. Use external data before paid benchmarks. No merge authorized.

## Recomputed paired evidence
Source: https://github.com/KonghaYao/frontier-harness-eval/blob/main/results/eval-data.json ; historical source blob and eligibility in PAIRED-HARNESS-CASCADE-REPLAY.md. Re-fetched and calculated all 20 ordered pairs among five complete-cost harnesses, Kimi K3, 30 tasks. One attempt per cell; no identical-retry control. Oracle triggers clean restart only after known failure; no new inference. Costs are first-cold USD proxy.

For initial total C, successes S, added cost K, recovered tasks G and overhead H, cascade beats initial CPA iff K+H < G*C/S. This simplified form assumes only failed tasks are escalated and no prior successes are lost; for replacement policies use net resolution change (recovered minus lost successes). For a fixed comparator with CPA B and resolution R, require S+G >= R and H <= B*(S+G)-C-K. These are deterministic replay inequalities, not statistical guarantees. An oracle-failure policy is not necessarily globally optimal: selective escalation could outperform it. The full derivation, caveats for expected incremental value, matched-budget protocol and offline grader-control evidence are in [OFFLINE-ECONOMIC-VALIDATION.md](OFFLINE-ECONOMIC-VALIDATION.md).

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


## Comparative interpretation audit — 2026-12-10
Recomputed from SWEBENCH-CATALOG, PAIRED-CASCADE-REPLAY, STATIC-COMPARISON, RETRACE-RECOVERY-ECONOMICS and VERIFIER-ECONOMIC-GATE; arithmetic audit of existing evidence, not fresh external execution. Do not use different comparators to rank strategy classes.

| Model cascade | CPA reduction vs second fixed | CPA increase vs first fixed |
|---|---:|---:|
| Haiku -> Sonnet |10.38%|66.20%|
| Haiku -> Opus |12.48%|72.91%|
| GPT mini -> GPT-5.2 |36.36%|392.87%|
| MiniMax -> Kimi |24.87%|60.84%|
| MiniMax -> Gemini |54.03%|123.27%|

None of these five reduces first-stage CPA. Their value is in purchasing additional resolution, sometimes more cheaply than a stronger fixed alternative. Among all recorded fixed and these five model replay points, the sample cross-provider CPA/resolution frontier is GPT-5 mini (281/.083988), MiniMax M2.5 (379/.096689), MiniMax->Kimi (395/.155513), MiniMax->Gemini (407/.215876). This is a point frontier with historical tariffs, not a provider-normalized or deployment result; cross-provider pools are optional, and more unexamined cascades may change the frontier. Harness replay point frontier remains Exo, Pi, Pi->Exo, Codex->Exo; do not infer harness switching is intrinsically inferior.

Jev external routed vs fixed: Pi CPA reduction 36.01%, resolution +4.05pp, exact two-sided McNemar p=.6291; mini-SWE 62.20%, -2.70pp, p=.8145; DeepSeek 27.78%, 0pp, p=1; Codex 6.52%, 0pp, p=1; Terminus-2 17.86%, +14.86pp, p=.0192 (timeout confound, unadjusted for multiple comparisons). Non-significance is not equivalence or noninferiority. Cost uncertainty not computed from this aggregate table; missing cheap-only control prevents optimality claims. RETRACE approximate CPA reductions 23.78% and 31.81%, rounded paper costs; reusable implementation and independent reproduction unverified.

For replacement-policy model S'=S+rT-fE, equal strong-fixed resolution requires r >= (R-S+fE)/T. Haiku/Opus at f=0/.1: r>=.82258/.84032; GPT mini/5.2: .81373/.83235. At r=.9,f=.1, overhead ceilings vs strong fixed .076605 and .172078 USD/task. Hypothetical uniform conditional errors, not measured detector performance. AUROC alone does not establish feasibility at these operating points.

Decision: no architecture winner, no hard restriction to one harness or two models, no mathematical elimination of joint switching from missing data. First compare simple fixed, repeat, timeout and same-model recovery with actual model-routing candidates, and add harness/joint switches if incremental value survives matched comparisons, decision error, costs and uncertainty. Simple starting scope is an engineering hypothesis, not an empirical finding. No paid inference or merge.

## Task-bootstrap audit and replay fixture — 2026-12-10
Re-fetched original blob 00ce29e31de583bfdaf7d1e222f9ca30802b66f4. Recomputed 5 fixed and 20 ordered oracle policies in JS; sample frontier unchanged: Exo 16/$1.04517 CPA, Pi 18/$2.43297, Pi->Exo 20/$2.68965, Codex->Exo 22/$3.43848. 10,000 paired bootstrap resamples of 30 task indices (LCG seed 20261210, sorted IDs, percentile interval): Pi->Exo minus Codex fixed CPA -0.77864, 95% interval [-2.34053,+0.68116], resolution difference interval [-20,+20] pp, non-strict simultaneous dominance in 54.95% resamples. Codex->Exo minus Codex CPA -0.02982, interval [-0.65381,+0.40959], resolution difference [0,+16.67] pp, dominance 49.69%. Intervals descriptive, unadjusted for selection among policies; neither demonstrates robust economic dominance. Bootstrap fraction is not probability of true dominance. Historical fixture and Python evaluator regression added; CI of new commit required before claiming Python execution. No repeats in source, no live handoff, no paid inference. G1 prior synthetic CI run 48465786451 success at 70e7ced.

## Exhaustive historical model screen — 2026-12-10
Pinned SWE-bench/experiments commit 40f164d5b8f1d249bf95a6df8b74b577fd8e519d; all eleven per_instance_details.json files retrieved, validated 500 identical task IDs, binary verdicts and finite nonnegative costs per arm. 5,500 observations; 11 fixed and 110 ordered oracle restart strategies, no repeat control. Full numeric report and source blob hashes in ../data/swebench-model-replay-summary.json. Historical tariffs, no verifier overhead; JS calculation, not live inference. Six global point-frontier policies: GPT mini 281/.083988, MiniMax 379/.096689, MiniMax->GPT mini 392/.111539, MiniMax->Kimi 395/.155513, MiniMax->Gemini 407/.215876, MiniMax->Opus4.6 411/.341272. 15/110 improve their own first-stage CPA, generally strong-to-cheap; 115/121 point dominated globally, not statistical elimination or within-provider elimination. Within OpenAI frontier GPT mini fixed and GPT mini->5.2; Anthropic frontier Haiku fixed, Opus4.6 fixed, Haiku->Opus4.6, Haiku->Opus4.5, Opus4.6->Sonnet4.5, Opus4.6->Opus4.5. Other model families only one arm each; family grouping is a proxy, actual provider endpoint not established. No equal-tariff normalization (token categories absent). 5,000 paired task bootstrap draws per global frontier cascade vs strongest fixed Opus4.5 (no fixed arm reaches the cascade point resolution), seed 20261210 LCG, sorted task IDs; unadjusted exploratory intervals, no held-out selection. CPA differences all negative intervals; resolution differences MiniMax->GPT mini [-1.2,+4.4]pp, ->Kimi [-.4,+4.8]pp, ->Gemini [+1.8,+7.4]pp, ->Opus4.6 [+2.8,+8.2]pp. Do not declare significance after selection or generalize historical versions. G1 fixture precision correction f882b83 compares exact costs with published seven-decimal rounding tolerance; no data altered. Next: repeat and executable decision policies; do not treat oracle as classifier.

## External executable routing audit — 2026-12-10
Re-fetched Jev pinned f2932199e1ef1d9f089b51d39430c87be0f560b5 protocol, router.py (blob c7b54996c101bde551f80303e37af602faa8e688), decision.py (e411b02258fa6983906e8d8d4f67e3fee80d0a0e) and both task CSVs (646eca56997bf89cc98960f60159aae1f78bdea8, f34c6aeafe003bc1220becb95a1eb2b2bf5bba24). Matched task pairs, 10,000 paired task bootstrap draws per harness, LCG seed 20261210, percentile intervals, unadjusted. Negative delta CPA favors routed. Reported zero costs retained but billing completeness not independently established. No noninferiority claim.

| Harness | N | delta CPA USD | 95% interval | resolution difference 95% pp | zero cost rows |
|---|---:|---:|---|---|---:|
| codex | 20 | -0.012975 | -0.079850 to 0.035209 | -15.00 to 15.00 | 1 |
| dsh | 74 | -0.396245 | -0.744835 to -0.120203 | -8.11 to 8.11 | 6 |
| mswe | 74 | -0.854053 | -1.241951 to -0.557249 | -13.51 to 8.11 | 4 |
| pi | 74 | -0.420657 | -0.787338 to -0.137579 | -6.76 to 14.86 | 7 |
| t2 | 74 | -0.069920 | -0.303616 to 0.088705 | 4.05 to 25.68 | 1 |

Codex actual historical pair GPT-6.1 Sol medium / GPT-6 Luna low, not GPT-5 mini; Gemini arms use Argon/Flash-Lite. One run per arm, no test fast-only comparator. Terminus timeout confound; protocol threshold tuned on dev for lite. Router interface accepts typed question and state, returns probability distribution, tier, reason and costs; deterministic rules backend detects repeat action/error signals, hosted or local decision backend via /v1/systemone, first strong and finish redo. Rule backend cannot judge task completion. No measured classifier accuracy or joint switch. Source parser normalizes probabilities but does not explicitly reject nonfinite/negative values, and fallback session key hashes system/task rather than unique execution identity; investigate before integration, not claims of observed failures. Reuse candidate for offline contract probe, not approval. No new paid inference or training. Prior head ba17d6c CI run 48466889164 success.
