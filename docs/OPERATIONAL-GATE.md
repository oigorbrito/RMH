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

**NO-GO for provider-backed use or claims of real economic benefit.** Offline policy wiring, fixture checks and public task-grader controls do not authorize external execution. The adaptive replay estimates remain synthetic code-path inputs; historical replay and fixture charges are not operational measurements.

The offline close and reproducible task-grader control results are recorded in [OFFLINE-ECONOMIC-VALIDATION.md](OFFLINE-ECONOMIC-VALIDATION.md). `examples/operational-preflight.template.json` is a human checklist only; it is not loaded by the MVP and does not enable execution.

Unclosed preflight items:

- Provider and endpoint are not selected; current model IDs, snapshots, tariff categories and billing rules are not frozen.
- No provider credentials are authorized or configured. No independent provider-side financial cap, retry ceiling or concurrency limit has been established; the local ledger cannot guarantee a hard spend cap, especially for unknown billing.
- Official task verifier workers passed the selected public-task controls, but no whole-agent deployment sandbox, network allowlist, artifact-custody control or end-to-end process-kill boundary is established. `ProcessRunner` only manages local child processes and is not a sandbox. Harbor features were reviewed statically; Harbor Trial was not integrated or executed.
- The selected verifiers passed reference-solution and untouched-starter controls. Their population error rates, representativeness and independent adjudication procedure remain unmeasured; the fixture verifier is not a real-task evaluator.
- An offline matched-budget protocol now exists, but no specific task sample, approved spend budget, provider configuration, confirmatory preregistration or operational recovery estimate exists.
- Cost reconciliation, logs and unknown-billing treatment need validation against provider invoices before any economic conclusion.

Human authorization is required before selecting a provider/endpoint, supplying credentials, approving models and tariffs, setting an independent total-spend cap and concurrency/timeout limits, approving task subset, sandbox and verifier, or running any paid inference. Select and commit a project license only with maintainer authorization. No merge is authorized by this status. Reassess the economic gate after operational controls and a preregistered validation protocol have evidence; do not promote synthetic estimates to measured evidence.
