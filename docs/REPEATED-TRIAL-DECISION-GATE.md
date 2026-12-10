# Repeated-trial decision gate — 2026-12-10

No new benchmark runs, inference, training or merge. Two previously inaccessible published trial-level sources recovered. Historical versions only.

## Protocol

Use the same task identity and three recorded repeats per configuration; all six ordered distinct repeat-label pairs (i,j) per task for every strategy, including same-configuration retry. Each fixed attempt is counted twice; divide counts and dollars by two to compare single-attempt aggregates. The resulting 60 or 312 replay scenarios are **not independent trials**, only 10 or 52 task clusters. Distinct repeats and clean restarts, no assumption of independent failures. All strategies predeclare a second configuration; oracle only escalates on hidden failure (optimistic, not deployable). Observable policies use execution exception, elapsed >=900s at completed-attempt boundary, or unconditional replacement; all additional costs charged, no verifier/decision fee in point estimates. No hidden verdict supplied to observable policy. No early-stop savings, no held-out policy selection, no generalization claim.

HarnessMark: https://fariszr.com/benchmarks/data/harnessmark-2026-11.json ; source SHA256 in fixture. 560 rows; 480 in four models with three repeats, 80 single repeats excluded from matched pool. 9 partial, 1 recovered usage. Exclude whole Luna/Claude Code and Sol/Codex arms for strict cost coverage (14 eligible arms, 420 records, 798 strategies). All 16 arms sensitivity gives 1040 strategies, same point frontiers. Original agent timeout only as exception; never verifier outcome. Source uses API-equivalent cost of observed usage, excludes replaced/superseded attempts; counted replacements retained, not claimed full cost. Pi 1.6.0 historically, not current 1.8.0. No trajectory text or actual classifier probabilities.

| Strategy | Success | CPA USD |
|---|---:|---:|
| DeepSeek Flash/Pi fixed | 46/60 | .194881 |
| DeepSeek Flash/Pi retry oracle | 54/60 | .207632 |
| DeepSeek Flash/Pi -> Luna/Pi oracle | 55/60 | .266430 |
| DeepSeek Flash/Pi -> DeepSeek Flash/OpenCode oracle | 57/60 | .202930 |
| DeepSeek Flash/Pi -> Luna/OpenCode oracle | 57/60 | .281384 |
| DeepSeek Flash/OpenCode retry oracle | 60/60 | .208893 |
| DeepSeek Flash/OpenCode fixed | 48/60 | .216843 |
| DeepSeek Flash/OpenCode retry elapsed >=900s | 51/60 | .368509 |

Best oracle same-harness retry has 100% in this small replay; no corresponding operational verifier. Exception rule misses all 12 initial DeepSeek/OpenCode failures. Paired task bootstrap (2000 draws, seed 20261210) comparing OpenCode retry vs Pi->OpenCode oracle: resolution delta +5pp, 95% descriptive interval [0,10]pp; CPA difference +.00596, interval [-.04930,.05527]. Not adjusted for exploratory selection. No superiority claim.

## Frontier Shootout

Source: https://github.com/garrytan/g-harness-evals/tree/89f10a8fb7cea3d547bac0315a67dbacdf05a78c/docs/benchmarks/2026-11-16-frontier-shootout/results/shards ; all 40 published JSONL shards, 6530 rows. 35 Terminal-Bench 2.1 cells, 52 tasks x 3 attempts (5460); five fresh-set cells excluded (1070). Source hashes, per-cell exclusion reasons and exact rational frontier results committed in data/repeated-screen-summary.json. Use benchmark revision d49e28f1 and task ID (not a cryptographic task-content hash) plus source revision and cell ID. Same task set enforced by replay. Conservative score requires completed termination, grade pass, no consent violation/approval stop. This independently defined scoring can differ from author analysis. Model/infra/exam faults or unknown grades exclude entire cell; all strict unknown/unpriced/reserved cost cells excluded. Cost includes recorded usage + recorded first_run_usd + replaced_usd; unrecorded costs unavailable. Exception is timeout/harness_error; elapsed is wall time proxy (may include verification/overhead and contention), not decision-time latency; exploratory only.

Strict: 11 of 35 cells, 1716 rows, 495 strategies. Important cheap DeepSeek excluded due to unpriced/reservation data. Do not conflate strict with full benchmark.

| Strategy | Success | CPA USD |
|---|---:|---:|
| Sonnet/Pi fixed | 252/312 | .179833 |
| Sonnet/Pi -> Sonnet/Pi oracle | 278/312 | .205491 |
| Sonnet/Pi -> Sol/Pi oracle | 291/312 | .204964 |
| Sonnet/Pi -> Sol/Pi exception | 270/312 | .198002 |
| Sol/Pi -> Opus/Claude Code oracle | 299/312 | .286380 |

Charged-cost sensitivity: include reported reserved amounts and incomplete cost coverage as charged proxy, not known provider cost; 25 cells, 3900 rows, 2525 strategies. Do not interpret as strict economics or proof of budget cap.

| Strategy | Success | CPA USD |
|---|---:|---:|
| DeepSeek/Pi fixed | 230/312 | .090699 |
| DeepSeek/Pi retry oracle | 266/312 | .099797 |
| DeepSeek/Pi -> Sonnet/Pi oracle | 283/312 | .117023 |
| DeepSeek/Pi -> Sol/Pi oracle | 291/312 | .129282 |
| DeepSeek/Pi -> Sol/Hermes oracle | 293/312 | .208488 |
| DeepSeek/Pi -> Sol/Pi exception | 258/312 | .116474 |

Decision: preserve same-configuration retry and model-only interventions as mandatory controls. Harness-only is competitive in HarnessMark; joint escalation adds little at a much higher CPA in this sensitivity. No universal winner. Oracle gains depend on failure detector; observable exception/elapsed policies show much less gain. Neither source has matched live continue vs restart trajectories or calibrated action classifier labels. No operational policy approved.

Reproduce: `python -m scripts.repeated_screen` for HarnessMark. Clone pinned external repo; `python -m scripts.import_shootout PATH_TO_CLONE /tmp/shootout.json` (add --charged for sensitivity); load JSON into `scripts.repeated_screen.screen(data, complete=True)` (False for charged). No network during import if blobs present. Source-specific hashes and results in summary. No new paid tests.

## Continuation probe

Pi 1.8 native SessionManager.create/open persists SDK session across two external processes at completed-turn boundary. Fixture uses two independent scripted model prompts, verifies both user messages in upstream transcript, partial artifact preserved then completed, same execution ID and correct cumulative ledger. Not mid-request pause/resume, not live provider continuation. ProcessRunner now binds prior handle to exact task/config/running status; no sandbox claim. mini-SWE 2.4.6 DefaultAgent.run resets messages; public step() exists, but no native durable resume API identified. Do not invent parallel state restoration; mini durable continuation remains GAP. Actual SDK tests locally 12 passed (unmodified Pi package for local test), canonical 47 passed; CI on new head must verify hybrid backports and isolation.

## Correction: exception recall is label-coupled

The exception metrics above cannot establish classifier precision or specificity. The importer defines success only when termination is completed, and its exception signal is timeout or harness_error. Therefore every flagged initial attempt is defined as failed by construction: false positives are structurally zero, and the previously reported 40% recall for Sonnet/Pi is the share of definitionally failed attempts that terminate with those statuses (12/30 original trials), not independent predictive accuracy. The 75% conditional recovery and cost are retrospective pair-replay estimates, not measured deployed interventions. This scoring differs from the published verifier-grade outcome: a timeout can have reward=1. Existing paired datasets lack an independently defined pre-decision signal and final success label sufficient to validate classifier accuracy. Do not use this number to select an operational classifier.
