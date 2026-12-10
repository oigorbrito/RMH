# Observable decision screen — 2026-12-10

Exploratory historical replay, not a deployed router, not held-out policy selection.
Run `python -m scripts.decision_screen` from the repository root.

## Evidence and controls

FrontierHarness fixture (source blob 00ce29e31de583bfdaf7d1e222f9ca30802b66f4): five fixed and 100 restart controls on 30 common tasks. Fixed USD spend thresholds 0, .25, 1, 2, 4; no fitted thresholds. Only completed first-attempt reported cold-cost proxy used; no elapsed or tool traces available in fixture. The threshold is an assumed observable settled cost, not an early stop. Threshold zero is always restart. Second replaces first even when first was correct. All costs charged. The point frontier includes Exo fixed (16/30; CPA 1.0452), Exo->Pi at $1 (18/30; 1.4307), Exo->Codex at $1 (19/30; 2.2515), Codex fixed (20/30; 3.4683), Exo->Codex at $.25 (21/30; 4.0149). Other identical points omitted here. No conclusion that the thresholds generalize.

Jev historical Terminal-Bench 2.0 test CSV, commit f2932199e1ef1d9f089b51d39430c87be0f560b5:
https://github.com/JevAgentHarness/JevAgentHarness/blob/f2932199e1ef1d9f089b51d39430c87be0f560b5/bench/results/test_flash_lite_per_task.csv
blob f34c6aeafe003bc1220becb95a1eb2b2bf5bba24; original SHA256 recorded in fixture. Six arms (three harnesses, strong fixed and deployed Jev) x 74 common tasks = 444 rows. Terminus excluded due to historical timeout confound. Keep all 74 tasks including missing elapsed (unknown; elapsed-only policy does not intervene), source-reported zero LLM cost and execution errors. Only AgentTimeoutError and NonZeroAgentExitCodeError identified as execution exception signals; never use verifier outcomes/exceptions or final reward as inputs. Signals recorded at completed-attempt boundary, exact timing of exception availability must be confirmed in real adapter. Six directional strong-model harness swaps x five deterministic policies (always, execution exception, elapsed >=300/600 seconds, spent >=1 USD). Fixed and externally executed Jev arms are comparators, not counterfactual second tries. No same-pair repeat records. No classifier training.

## Results (USD CPA, point estimates)

| First -> second on execution exception | Resolution | CPA | Failure recall | False escalation | Recovery among triggered failures | Lost successes |
|---|---:|---:|---:|---:|---:|---:|
| DeepSeek -> mini |53/74|1.8121|76%|4.08%|4/19|0|
| DeepSeek -> Pi |50/74|1.7085|76%|4.08%|1/19|0|
| mini -> DeepSeek |53/74|1.6515|60%|6.12%|5/15|1|
| mini -> Pi |53/74|1.5635|60%|6.12%|5/15|1|
| Pi -> DeepSeek |42/74|1.7486|40%|12.82%|4/14|1|
| Pi -> mini |40/74|1.8072|40%|12.82%|3/14|2|

No added decision/verification fee in point estimates (optimistic zero-overhead controls; overhead can be supplied). Among all 36 Jev-pool policies the point frontier comprises mini routed 47/74 at $0.5191, DeepSeek routed 49/74 at $1.0301, mini->Pi exception 53/74 at $1.5635. Relative to mini fixed (49/74; $1.3731), the last obtains 4 more net solves but increases CPA by 13.86%; compared with DeepSeek routed (49/74), marginal cost is ($82.8633463 - $50.47532323)/4 = $8.0970 per additional net solve. The latter combines different historical runs, so this is sample economics, not a causal estimate. At equal or lower resolution, the fixed/routed controls frequently dominate switches. Exception recall is not destination correctness: 19 flagged DeepSeek failures yield only one Pi recovery. This distinction is central to the action-value mechanism.

No independent held-out interval or decision-model accuracy claim. Threshold sweep is descriptive, not a selected operating point. No native Pi probabilities or Jev per-step counterfactual labels in these records; Jev actual result is end-to-end comparator only. No joint or same-config retry observation. Independent recovery remains a required control. Need matched attempts and decision-time signals, then evaluate calibrated incremental action values and uncertainty; don't promote the exception rule as definitive.

## Integration scope

Expanded actual SDK fixture probe to ten cases: fixed/stop, identical retry, model-only, harness-only and joint clean restart from each of Pi and mini; verify execution IDs, independent file contents, trajectories, ledger totals and fresh workspaces. No live session continuation claim: both external SDK fixtures deliberately reject prior state, while synthetic runtime tests cover continue. CI must confirm new probe. No paid calls, training or merge.

## Native Pi versus external Jev

The actual published Pi 1.8 npm example `examples/extensions/jev-router.ts` (Git blob 78130dd1c42f3897da0e1814db1c856071d097df) was inspected and executed with a scripted model registry. Pi Virtual Models is a request dispatch mechanism (user/continuation/retry/direct, messages, previous/failed model and branch state), not itself a classifier. The upstream example classifies initial prompt complexity once, picks Sol at p(complex)>=.5 else Terra (also fallback if classifier absent), stays on planning model through unsuccessful edits, then switches to Luna after first successful write/edit and sticks to it. Direct calls go to Luna. Scripted evidence confirms the route sequence, threshold and missing-classifier fallback; the old IDs are fixture labels only, not authorized current provider candidates. No actual classifier accuracy or paid inference. Upstream external Jev evaluates difficulty on each request with configurable thresholds, first/finish guards and fail-safe; its historical economic evidence cannot be transferred to the native phase-based policy. Native dispatch avoids RMH clean restarts for within-session model selection; cross-harness transitions remain an outer concern. No duplicate router implementation. CI for upstream native policy probe must be checked separately.

Previous commit 2d904493a3e197b3d9f3648b974dde0b41fde252: all four CI workflows success (48492390694, 48492390749, 48492390698, 48492390728), including expanded clean-restart matrix. This confirms actual mocked upstream execution, not economics or session continuation.
