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

User selected Pi 1.8.0 as integration baseline, not economic winner. Selective 1.9 backports tracked in PI-BASELINE.md. Native/external routing decision deferred. Current mini probe green (48469105228); Pi joint probe pending.
