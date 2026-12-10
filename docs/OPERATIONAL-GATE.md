# Operational authorization gate — RMH

Status: NO-GO for real inference; offline contract development only.

## Verified prior baseline
Commit 7a5864c: repository CI 48468391526 (36 tests), Jev CI 48468391524 (52 tests, loopback only). External command runner in this change is a protocol boundary tested with local Python child processes, not a real coding-agent adapter. Do not treat mock costs as measurements.

## Minimal real-test matrix (conditional, not approved)
Choose one provider with two current model IDs and two current harness releases supported by that endpoint; use the same tasks and verifier, fixed effort and budget policy. Start with fixed cheap/strong per harness; add same-configuration independent retry, same-harness model restart, same-model harness restart and joint restart, plus within-harness step routing where supported. Every policy compares against all relevant fixed controls and retry at matched budget. Use distinct execution IDs; no transfer of hidden verdicts. Freeze train/dev/test separation if calibrating later. Start with a small plumbing smoke, not a statistical benchmark; size actual study after variance and budget are known. No paid call until authorized.

## Required preflight
- Exact current stable published versions, hashes, interface/CLI commands and model snapshots; historical manifests are not release proof.
- Endpoint, permitted credentials, tariff categories, per-call token ceiling, total budget, timeout and maximum concurrency explicitly approved.
- Actual upstream agent adapter and independently enforced provider spend cap, including retries and unknown billing. Local reservation is not a provider hard cap.
- Task sandbox with network allowlist, independent grader, artifact custody, kill and timeout evidence. ProcessRunner alone is not a sandbox.
- Cost ledger reconciliation, logs, decision signals, matched baselines and independent repeats.
- No paid tests, new training or merge until authorization.

Historical candidate interfaces: FrontierHarness v1.1 adapters/command_agent.py blob 363ca4be3564eb3fe707461dacf4fea8d9ee7c97 uses Harbor BaseInstalledAgent, version pin, scripts, isolated environment, no migration. Reuse Harbor for benchmark environments where appropriate; do not replace it with ProcessRunner. Pi 1.9.0 published release now confirmed; mini-SWE-agent 2.4.6 and Codex 0.175.0 likewise. See ../data/current-candidate-versions.json. Current mini SDK offline probe added, pending CI. All operational preflight requirements remain. No winner selected.

User selected Pi 1.8.0 as integration baseline, not economic winner. Selective 1.9 backports tracked in PI-BASELINE.md. Native/external routing decision deferred.

## Current operational decision

**NO-GO for provider-backed use or claims of real economic benefit.** Offline policy wiring, loopback simulator tests, local Harbor trials and public grader controls do not authorize external execution. The adaptive replay estimates remain synthetic code-path inputs; simulated cost, historical replay and fixture charges are not operational measurements.

The offline close, public verifier controls and current simulator-only OpenRouter/Harbor evidence are recorded in [OFFLINE-ECONOMIC-VALIDATION.md](OFFLINE-ECONOMIC-VALIDATION.md) and [OPENROUTER-SIMULATOR-VALIDATION.md](OPENROUTER-SIMULATOR-VALIDATION.md). The two model profiles are dated public candidates for simulation only, not approved live selections or an economic winner. `examples/operational-preflight.template.json` is a human checklist only; it is not loaded by the MVP and does not enable execution.

Control-by-control status with the test evidence for each item is in [OPERATIONAL-CONTROLS.md](OPERATIONAL-CONTROLS.md). Harbor re-execution with exact pins and provider-side cap remain GAP; the items below stay open.

Unclosed preflight items:

- No real provider/endpoint, credential, live model snapshot or tariff is approved. Public OpenRouter catalog and Artificial Analysis snapshots are recorded for simulator tests only.
- No provider credentials are authorized or configured. No key limit, credit balance, provider-side total cap, concurrency setting or invoice reconciliation was inspected. OpenRouter's documented workspace in-flight behavior can overrun a configured budget; the local ledger is not a hard cap. Mini sends no explicit output-token field, and Pi 1.8 defaults to `max_completion_tokens=128000`; no real per-call token limit is approved.
- Harbor 0.28.0 was exercised locally with the simulator and the two selected public task graders. Agent and verifier HTTPS probes were blocked and timeout cleanup was observed on that Docker Desktop backend; this does not prove all egress paths or another backend. Harbor is not an RMH dependency or ledger integration. `ProcessRunner` itself is not a sandbox, and production artifact custody/egress remain GAPs.
- The selected verifiers passed reference-solution and untouched-starter controls. Their population error rates, representativeness and independent adjudication procedure remain unmeasured; the fixture verifier is not a real-task evaluator.
- An offline matched-budget protocol now exists, but no specific task sample, approved spend budget, provider configuration, confirmatory preregistration or operational recovery estimate exists.
- Cost reconciliation against real provider invoices remains unverified. Harbor's result JSON records simulated cost/usage but is not wired to the RMH ledger; token-category semantics differ. Unknown or incomplete billing still blocks further attempts.

Human authorization is required before selecting a provider/endpoint, supplying credentials, approving models and tariffs, setting an independent total-spend cap and concurrency/timeout limits, approving task subset, sandbox and verifier, or running any paid inference. Select and commit a project license only with maintainer authorization. No merge is authorized by this status. Reassess the economic gate after operational controls and a preregistered validation protocol have evidence; do not promote synthetic estimates to measured evidence.
