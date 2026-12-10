# Offline economic validation and preflight

Status: **offline closing block only**. This document does not authorize paid inference, training, a merge, or a real-agent run. `examples/operational-preflight.template.json` is an unapproved checklist template; `scripts.mvp` does not load it. Its nulls and `execution_enabled: false` are deliberately non-runnable.

## 1. CPA arithmetic audit

Let the initial policy cost `C` and solve `S` tasks, so its CPA is `C/S` (`S > 0`). An intervention has added cost `K`, decision/verifier/other incremental overhead `H`, and net change in solved tasks `ΔS`. Its final CPA is `(C + K + H)/(S + ΔS)`. It improves the initial CPA iff:

```
(C + K + H)/(S + ΔS) < C/S
K + H < ΔS * (C/S)
```

The second form assumes a positive final solve count. For restart/replacement policies, `ΔS` is **net** resolution change: successes recovered minus initial successes lost. Counting only recovered failures overstates value if the replacement can lose a prior success. If `ΔS <= 0` and incremental cost is nonnegative, the action cannot improve CPA. If `S == 0`, initial CPA is undefined; compare each policy against a fixed reference with nonzero resolution instead.

Against a fixed comparator with CPA `B`, reference resolution `R`, and total cost `C`, the corresponding conditions are `S + ΔS >= R` and `H <= B*(S + ΔS) - C - K` (use strict `<` for strict CPA improvement). These are accounting identities, not confidence guarantees.

`scripts.policy_eval.expected_incremental_value(δ, k, V)` computes `δ*V-k`: expected net value at an externally supplied value `V` per net additional success. It is not itself a CPA ratio and does not estimate `δ`. It improves the CPA threshold against a fixed reference `B` only when `V` is that reference CPA and the action's expected net change/cost are measured on a comparable population; selecting a policy should still report its full expected total cost and resolution. `choose_action` maximizes this supplied linear value, not the ratio CPA. No replacement of the existing policy is warranted by the arithmetic alone; the missing input is calibrated, task-conditional evidence.

Historical example from the economic-elimination replay: Codex fixed solves 20/30 at CPA 3.4683 (so `C ≈ 69.366`). Codex→Exo adds 2 solves at about `$6.281`; the pre-overhead allowance is about `$6.937`, leaving at most `$0.656` incremental overhead. Over that ceiling the cascade worsens CPA. This one historical, oracle-triggered replay has no repeats and is not an operational estimate.

## 2. Preregistered matched-budget evaluation protocol

Freeze this protocol, task list/revisions, configuration, verifier and analysis before any provider run. There is no authorized sample size or financial amount in this document; first derive those from a separately approved capped plumbing pilot and observed variance. A plumbing smoke is not efficacy evidence.

### Arms

| Arm | Post-failure action |
|---|---|
| Fixed | One run at the prespecified fixed model+harness. |
| Retry | Independent clean retry of the same model+harness. |
| Model-only | Change model; hold harness and other settings fixed. |
| Harness-only | Change harness; hold model and other settings fixed. |
| Joint | Change model and harness together. |
| Adaptive | Choose among the above from logged, decision-time observable signals and frozen estimates; never use hidden grader labels. |

Use the same task instances, input seeds, initial configuration, effort limits, verifier, software/image digests and per-task total-spend ceiling. Compare at equal total budget as well as the resolution/CPA frontier; equal attempt count alone is not a budget match. Randomize run order, use isolated fresh workspaces and distinct execution IDs, and do not transfer hidden verdicts, artifacts or state across arms unless state transfer is itself the preregistered treatment. Retries/replicates must be independent and individually logged; do not assume independent failures. Freeze a development/held-out task split before tuning any adaptive rule.

### Outcome and accounting

Primary outcome: binary task resolution under the pinned independent deterministic grader, with all mandatory tests passing. Do not create partial credit after observing results. Report per arm: attempted/completed/failed/timed-out tasks, resolution, total and incremental cost, CPA (undefined at zero solves), intervention rate, recovered and lost successes, decision/verifier/isolation overhead, and missing or censored records. Count failed calls, retries, token usage, verifier work and infrastructure charges. Unknown spend is not zero: stop further calls, mark cost unavailable, and exclude from CPA rather than impute it.

Every policy gets the same approved total cap per task and total cap for the study; enforce them at the provider as well as locally. Report provider charge separately from compute/verifier overhead. Never claim savings from local ledger reservation alone.

Estimate uncertainty with paired task-cluster bootstrap (resamples at task/instance level, with repetitions nested inside tasks); report the preregistered interval and missingness. Choose final sample size from a cost/variance or power analysis before the confirmatory run, not by repeatedly inspecting significance. A small offline smoke only demonstrates wiring. Adaptive estimates must be evaluated on held-out tasks, and the final report must include all attempted tasks and failures.

## 3. Harbor reuse assessment

Static source review at `harbor-framework/harbor` commit `2bcc934e30ef8f722d648b291c7e8a23449c4901` (release 0.28.0) found separate verifier-environment support in `src/harbor/trial/trial.py` and inference-host/network allowlist configuration in `src/harbor/trial/network_policy.py`. This is a plausible reuse point for task orchestration, task isolation and distinct verification; do not build another benchmark/sandbox framework or add Harbor as an RMH dependency in this change.

Limits: Harbor's public source alone did not establish provider-side financial caps or invoice reconciliation. `ProcessRunner` is not a sandbox. A later local Harbor 0.28.0 simulator run exercised the two selected Terminal-Bench tasks and specific agent/verifier egress probes; see [OPENROUTER-SIMULATOR-VALIDATION.md](OPENROUTER-SIMULATOR-VALIDATION.md). This does not prove endpoint-wide egress or generalize beyond that Docker Desktop backend. Harbor is not an RMH dependency or ledger integration. Before any adoption, pin Harbor/backend versions and verify controls on the exact deployment backend.

## 4. Public task candidates and offline grader controls

Source is `harbor-framework/terminal-bench` commit `d67599388f60e132642ea8b428f31a2f7e3268cc`; the task-directory Git trees below are exact, and both `task.toml` files declare version 2.4.0. No agent was run. The official reference solution was used only as a positive control; the unmodified task starter was the negative control. Test images/dependencies were built from the task's pinned Dockerfiles/lockfiles (those builds fetched public images/packages); the positive and negative verifier executions used `docker --network none`. No model/provider endpoint, credential or paid inference was involved.

| Task | Verifier/control result | Interpretation |
|---|---|---|
| `terminal-bench/session-window-debug@2.4.0` (tree `58823458c2e8b7326e0d21a9b4ab964ec8e16dde`) | Official verifier: reference solution 10/10, reward `1`; untouched starter 5/10, reward `0`. | Deterministic synthetic event-time/session scenarios; the grader rejects the known-buggy starter and accepts the reference. Five passing starter tests do not mean the negative control was rejected by every assertion; overall reward was zero. |
| `terminal-bench/cargo-flight-dispatch@2.4.0` (tree `89c3df32af253f6b3185de72d776aeeb69d90090`) | Official `tests/verify.py`: patched reference 40/40, reward `1`; untouched starter 18/40, reward `0` (22 failed). | Independent calculation checks routing, wind, fuel, weight, safety flags and feasibility. The negative control was rejected; individual passing checks are expected. This is safety-themed synthetic data, not flight-planning certification. |

These controls validate only the pinned graders' basic positive/negative discrimination. They do not establish grader soundness/completeness, task representativeness, agent quality, economic value, repeatability across a task population, or suitability for paid inference. `interleaved-vigenere` was not selected because its current verifier creates unpredictable per-run secrets; `math-eval-grader` was excluded because its task requires a GPU/model-based grader. Do not widen the task catalog without a decision-changing hypothesis.

## 5. Current adapter boundary and fail-closed status

`python scripts/mvp.py` supports the existing `mini-swe-agent@2.4.6` and `pi@1.9.0` fixture adapters plus an optional `provider_simulation` mode for the bundled `Create answer.txt` task. Simulation mode accepts only numeric-loopback HTTP and the two dated public profiles; `config_pair` rejects all other models/harnesses, and `execute` rejects unknown settings and real endpoint/credential fields before workspace creation. It does not load `.env` or real provider credentials; adapters install a synthetic key. No live-provider adapter is registered, so real inference remains blocked.

The adapter audit now distinguishes fixture-only operation from the added simulator-only path: `probes/mini/adapter.py` uses Mini-SWE-agent 2.4.6's native OpenRouter model only against numeric loopback in simulation, and retains its deterministic fixture mode; `probes/pi/adapter.mjs` asserts Pi SDK 1.8.0 and similarly uses the built-in OpenRouter model only against the simulator while retaining faux-provider fixtures. Neither takes a real endpoint or credential. The `Runner` contract requires a reserved cap before billable work and unknown costs stop without automatic retries, but the SQLite ledger is local accounting only. It cannot impose a provider hard cap. `scripts.process_runner.ProcessRunner` runs an executable without shell and controls local child processes; it does not provide OS/container isolation, network egress policy, or provider billing controls.

Use `examples/operational-preflight.template.json` as a human checklist only. Supply no secrets in the file: record an environment-variable name and provision the secret in an approved secret manager. The template is intentionally unapproved, contains null required values and is not loaded by `scripts.mvp`; filling it does not enable execution.

## 6. Recovery-estimate evidence requirements

An estimate may be used for an operational decision only when it states a provenance class/source and is supported by repeated, matched outcomes conditional on signals available at the decision time. Pin task distribution and held-out split, model/harness versions, verifier, action, attempt budget, provider tariffs/cost scope and signal definitions. Estimate **net** resolution change including false escalations and successes lost under replacement, plus incremental cost including decision, verifier, isolation and failed attempts. Report uncertainty and calibration/selection procedure; never infer action recovery from overall accuracy/AUC, aggregate oracle replay, a synthetic fixture, or unverified historical charge. Missing cost/outcome or unobserved billing is unknown, not zero. Do not invent probabilities, train a model, or repeat historical research absent a new falsifiable hypothesis.

No current empirical operational recovery estimate exists. `examples/offline-cascade.json` estimates remain synthetic fixture-only inputs, not eligible to authorize action.

## 7. Readiness checklist (current status)

| Requirement | Status | Evidence / remaining work |
|---|---|---|
| Offline CPA relation audited; existing policy retained | PASS | Exact identities above; policy accepts externally supplied estimates and is not a CPA-ratio optimizer. |
| Matched-budget six-arm protocol specified | PASS | This document; actual sample size/budget must be preapproved and derived before confirmatory use. |
| Two selected public deterministic graders run with positive and negative controls | PASS | Pinned Terminal-Bench 2.4.0 task verifiers; tests executed with network disabled; no agent. |
| Harbor reuse assessment | PASS | Harbor 0.28.0 ran the simulator with the selected public graders; local egress/timeout/artifact evidence only, not an RMH dependency or general deployment guarantee. |
| Real adapter/provider/model/tariff/credential interface | GAP | Pi/Mini adapters support the loopback simulator and public snapshots only; no real endpoint, credentials, account settings or approved live profile. |
| Real execution blocked in current MVP | PASS | Real/DNS endpoints and unapproved provider fields/profiles are rejected before workspace creation; simulator accepts numeric loopback only. |
| Provider-enforced spend cap, concurrency and timeout policy | GAP | Public OpenRouter controls reviewed, but no account key/balance was inspected or cap configured. In-flight completion can overrun a workspace budget; local ledger is not provider enforcement. |
| Isolation, network allowlist, artifact custody, kill/timeout evidence for whole agent | GAP | Local Harbor agent/verifier probes and timeout cleanup passed on one Docker Desktop backend. No universal egress proof, production sandbox or deployment artifact-custody control. |
| Independent real-task evaluator and adjudication error rates | GAP | Selected official graders passed controls only; population error rates unmeasured. |
| Recovery-estimate evidence requirements documented | PASS | Evidence contract specified; no values are invented. |
| Empirical operational recovery estimates | GAP | No repeated matched operational outcomes exist. |
| Provider, endpoint, models, tariff, credentials, limits and task subset approved | GAP | Human decisions required; template has no selected values. |
| Project license | GAP | `OSPS-LE-03.01`; maintainer choice required, agent must not select. |
| MFA, least privilege and repository branch/deletion protection | UNKNOWN_EXTERNAL | Repository platform settings cannot be proved by this local harness. |
| Paid inference, training, merge | NOT_APPLICABLE | None authorized or performed in this offline block. |

**Operational decision remains NO-GO.** Minimum human decisions before even a first real test: approve provider/endpoint and exact model snapshots; approve tariff categories and an independent provider-enforced total cap; approve credential handling; approve per-call token, time, concurrency and retry limits; select task subset and independent verifier; approve sandbox/network allowlist and artifact custody; approve a preregistered budgeted protocol and the specific paid test. A license decision is separate repository governance and remains with the maintainer. No merge is authorized.
