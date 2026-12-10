# Testing

## Canonical local verification

```bash
python scripts/harness.py
python -m unittest discover -s tests -v
```

SQLite tests must explicitly close read connections; the connection context manager only commits or rolls back. This matters on Windows, where an open handle prevents temporary database cleanup.

## Current test scope

The repository tests its verification harness and synthetic economic arithmetic (`tests/test_economic_gate.py`). These checks do not establish empirical resolution, cost savings or deployed routing. The separate Switchyard offline workflow checks pinned upstream code when executed; verify its exact run before making claims. No paid inference is required for canonical checks.

## Maturity trigger

- OSPS Level 2: automated tests must be run by CI before a change is accepted when required by the applicable control.
- OSPS Level 3: documentation must explain when/how tests run, and material changes must add or update tests according to documented policy.

The harness does not claim that a repository is at Level 2/3 merely because this file exists.

Offline replay tests (`tests/test_offline_replay.py`) exercise cost accounting, oracle semantics, invalid input, action classification and point dominance. Synthetic fixtures are not empirical results. Version freshness applies to current integration tests, not historical arithmetic fixtures.

Historical Jev probe is separate from canonical unittest discovery. CI `jev-offline-contract` installs dependencies, then runs upstream mock tests plus RMH probes with external network removed. No keys or paid calls. Check exact run conclusion before claiming verification.

`tests/test_policy_eval.py` checks observable-signal restart, false escalation, lost successes, exact accounting and economic action selection. Historical Jev contract run 48467528419 passed 51 tests on 54e930b; no current model compatibility or real economic benefit implied.

`tests/test_candidate_runtime.py` runs synthetic five-action orchestration, budget reservation, stop, invalid transitions, overrun and unknown-spend failures. G4 canonical CI 48467839528 passed 26 tests; Jev 48467839689 passed on 531f3fd. New runtime tests must be observed on their exact commit.

Ledger tests cover persistence, duplicate identities, unknown spend and recorded overrun. Jev composition probe runs real upstream rule router with mock agent outcomes under loopback-only CI. Prior canonical run 48468179150 passed 32 tests; new smoke must pass its own CI.

`tests/test_process_runner.py` validates local child-process protocol, restart workspace, continuation, timeout and ledger integration; no model or agent binary used. Prior 7a5864c CI 36 canonical and 52 Jev tests passed. Verify new CI separately.

`mini-upstream-offline` workflow installs exact published mini-SWE-agent 2.4.6, logs dependencies and executes the actual agent loop using deterministic model responses inside a network namespace. Checks independent file result, trajectory and ledger. Verify workflow before claiming executed.

`pi18-multi-harness-offline` also runs the configured `scripts.mvp` CLI against the mini/Pi fixtures in a network namespace and asserts the same two-attempt fixture route, spend `1/5`, verification, and empty pending ledger as Windows. This Linux step passed in hosted run 48526077190 on head `7595a4bd2121df5c8fd2b0c346ecea6fe1bd387e`.

Cross-platform CI closure on head `7595a4bd2121df5c8fd2b0c346ecea6fe1bd387e`: hosted `pi18-multi-harness-offline` run 48526077190 passed both Linux `probe` (job 149081028328) and Windows `windows-mvp` (job 149081029160); hosted `repository-harness` run 48526077414 also passed. The earlier head `0d1298e29a3f310be0f7f5d39aa158fcc786c474` run 48523906077 exposed a setup-only mismatch: `The version '3.12.16' with architecture 'x64' was not found for Windows 2025.` Its Linux probe passed. Selecting available Python `3.12` resolved this; hosted Windows used Python 3.12.10, while the Linux job remains pinned to 3.12.16.

`requirements/mini-windows.lock` remains separately generated for CPython 3.12.16 / x86_64 Windows with uv SHA-256 hashes, including `tzdata==2026.6`; Linux `requirements/mini.lock` is unchanged. Hosted Windows installed the Windows lock with `--require-hashes --only-binary=:all:` and completed `npm ci`. On the prior hosted Windows head, 54 canonical tests ran: 53 passed; `test_timeout_preserves_reservation` was skipped because process-tree cleanup used POSIX-only `os.killpg`. The economic-policy integration commit added Windows `taskkill /T /F` cleanup and a descendant-process regression test. Local Windows `python -m unittest tests.test_process_runner -v` passed all 8 tests, including timeout reservation and descendant termination. The hosted Windows canonical suite later passed all 62 tests on implementation commit `6e7f473d14e8a012f4934c8c7a9b762d8d1c66ea`. The six formerly blanket-skipped tests all run/pass: `test_bad_output`, `test_continuation`, `test_continuation_rejects_mismatched_identity`, `test_environment_not_inherited`, `test_external_joint_restart`, `test_unknown_config`.

Both hosted MVP smokes assert the same outcome from `examples/offline-cascade.json`: `fixture-cheap` / mini-SWE-agent 2.4.6 then `fixture-strong` / Pi 1.9.0; `verified=true`, synthetic ledger spend `1/5`, `pending=0`. Windows also passed this smoke locally. These are deterministic fixture/economic charges, not live model inference or measured provider costs. No paid API calls occurred. Linux runtime is network-isolated; the Windows runner has network access for setup, but the smoke uses only fixture adapters and has no model API credentials. Thus fixture smoke compatibility was verified on both OSes at the recorded prior head. The updated hosted Windows suite and cross-platform smoke passed on implementation commit `6e7f473d14e8a012f4934c8c7a9b762d8d1c66ea`; exact workflow run IDs are recorded below.

`pi18-multi-harness-offline` (file name kept for continuity) installs exact Pi 1.9.0 and mini 2.4.6 from their locks and tests joint restart with actual tool execution under loopback-only namespace. The Pi 1.8.0 hosted run 48526077190 is historical; the Pi 1.9.0 hosted run is not yet recorded (see PI-BASELINE.md).

Pi joint CI 48487522277 passed two tests; canonical 48487522225 passed 42. New MCP regression probe must be verified on its own head.

### Codemode selective replacement
MCP fixes verified at dbc5adf: 48488621601, 48488621556, 48488621632, 48488621548 all green. Adopt published 1.9 Codemode library and matched Codemode/Tool Search host modules in place of 1.8 counterparts; patch outputSchema and inlineBudget only in 1.8 core. No independent discovery implementation or router. Probe enables upstream SDK extension and invokes api() then a real nested fixture tool with scripted model. Pending CI. MCP host extension compatibility, bundled CLI, published-package integrity lock and live token/cost effect are not established; MCP remains disabled in fixture. Mixed package versions intentional, not a supported upstream release.

`python -m scripts.decision_screen` reproduces exploratory observed-signal historical results; `tests/test_decision_screen.py` validates matching, missing elapsed, counts and costs. Pi/mini workflow now exercises ten clean-restart/stop cases plus direct Pi diagnostics; verify new HEAD before claiming execution. Actual SDK continuation remains outside fixture scope.

`python -m scripts.repeated_screen` replays pinned HarnessMark rows, using six ordered distinct repeat comparisons per task; task-cluster bootstrap is descriptive. `scripts/import_shootout.py` imports all 40 pinned public shards offline from a clone with blobs present. New Pi SDK resume test checks actual persisted session across processes; mini durable resume not implemented. ProcessRunner rejects mismatched continuation identity. Verify current CI separately.

DecisionGym-Shift historical prediction audit: `python -m scripts.agentdecision_audit PATH_TO_SHIFT`; inputs and hashes in audit report. Unit tests check missing predictions, task weighting and duplicate identity. It does not test runtime switching.

Ledger regression covers a settled per-call overrun while total budget remains, and verifies that reopening the database still blocks a further reservation. This does not establish a provider-enforced limit.

Pi integration now installs the committed npm lock with npm ci, which verifies package integrity, and verifies SHA-256 of all three 1.9 backport archives before extraction. Local test exercised a modified archive as a negative control and ran the original backport and joint SDK probes. Python transitive dependencies and Jev probe remain separately unpinned; current CI must be checked on the new commit.

Python SDK probes install Linux x86_64 CPython 3.12 locked wheels with pip --require-hashes --only-binary, using requirements/mini.lock and requirements/jev.lock; direct inputs are in the corresponding .in files. All three affected workflows select Python 3.12.16. Local fresh-environment verification: Jev upstream/contract 52 passed, mini upstream 1 passed, Pi/mini 12 passed, canonical 49 passed. Check CI on the exact new HEAD.

Verified-runtime tests cover policy-driven joint escalation, verifying the last attempt, exact verifier/decision/runner fees, exhausted verification budget and unknown verifier spend blocking further reservations. Offline Pi/mini SDK integration checks both an initially correct artifact (stop) and incorrect artifact (switch model and harness) with a separate fixture file verifier. The fixture is not an independent real-world benchmark evaluator.

CLI end-to-end cases in probes/pi/test_joint.py run examples-equivalent configuration through the actual mini/Pi SDK fixtures; exercise both conditional stop and joint restart, final verifier and ledger/JSON outputs. Tests in `tests/test_mvp.py` reject unknown models/config keys and external provider settings before workspace creation.

### Economic-policy integration: local evidence

On the current working change, the Windows hash-locked venv ran the canonical suite: 62 tests passed, no skips. `python -m ruff check` passed on all changed Python files. The Pi/mini fixture integration matrix passed 16/16 tests, and the configured economic-policy CLI smoke returned `verified=true`, fixture spend `1/5`, two attempts and zero pending ledger reservations. The command and integration tests use local fixture adapters; they make no provider calls. `scripts.decision_screen` and `scripts.repeated_screen` executed: decision-screen results and repeated-screen outcomes are historical/replay data; adaptive recovery estimates are explicitly synthetic, not empirical. `python scripts/harness.py` reports `LOCAL_GAPS=1` solely for the unselected project license; external platform controls remain `UNKNOWN_EXTERNAL`. Hosted verification on implementation commit `6e7f473d14e8a012f4934c8c7a9b762d8d1c66ea`: `pi18-multi-harness-offline` run `48548998878` passed Linux probe job `149160624290` and Windows job `149160624840`; `jev-offline-contract` run `48548999003`, `mini-upstream-offline` run `48548999193`, and `repository-harness` runs `48548999030` (pull request) and `48548987590` (push) all passed. Windows log confirms 62 tests, no skips, and a passing fixture smoke. These are fixture/contract checks, not live model inference or economic validation. A non-blocking GitHub Actions annotation warns that Node.js 20 action runtimes are being forced to Node.js 24.

### Public task-grader positive/negative controls

On Terminal-Bench source commit `d67599388f60e132642ea8b428f31a2f7e3268cc`, two deterministic 2.4.0 verifiers were built from their task Dockerfiles and lockfiles; verifier executions used Docker `--network none`. No agent or model was run. The image builds fetched pinned public images/packages over the network; only the test runs were network-disabled. Session Window Debug: reference solution 10/10, reward 1; untouched starter 5/10, reward 0 (verifier image `sha256:8e39c9f245b9049c95b9f6729996e00f7f3922e03cbbfee6b80b2416cc3a54ac`). Cargo Flight Dispatch: reference solution 40/40, reward 1; untouched starter 18/40, reward 0 (22 failed; image `sha256:a53d9f8b66651acc7084b62edba983b0064b836d0aba8166dc4f58a2fe7d2ff7`). These are grader control results only; they do not establish agent quality or population-level grader error rates. See `docs/OFFLINE-ECONOMIC-VALIDATION.md` for task tree IDs, controls, scope and limitations. One initial Cargo run with `/logs` bind-mounted was rejected by RewardKit (`Invalid private path: Untrusted parent directory of /logs/verifier`); the verified run kept verifier logs in the container filesystem, then copied them out after exit.

### Pre-operational controls (offline)

The status of each control, with the test that exercises it, is in [OPERATIONAL-CONTROLS.md](OPERATIONAL-CONTROLS.md). Tests: `tests/test_request_controls.py` (request budget, ledger reservations, simulated reconciliation), `tests/test_credential_isolation.py` (false-canary regression with positive and negative controls, Mini `SYSTEMROOT` regression), `tests/test_operational_preflight.py` (unauthorized manifest classification and fail-closed CLI). None of them calls a provider.

### OpenRouter local simulator and Harbor trials

`tests/test_openrouter_simulator.py` exercises the original Mini-SWE-agent 2.4.6 and Pi 1.9.0 OpenRouter SDK paths against a scripted numeric-loopback server only. Run it with the pinned Linux or Windows Mini dependency lock, Node 22, and `npm ci --prefix probes/pi`; a system Python without Mini-SWE-agent is not a valid runner. A focused Windows run in the hash-locked venv passed 7 tests in 38.603s. Test coverage includes exact dated snapshot/model/provider/no-fallback request fields, dummy auth, tool calls, cost and token categories, HTTP 402/429/503, an HTTP-200 streaming 429 event, missing billing, incomplete output, timeout/unknown spend, and non-loopback rejection. It makes no provider call. See [OPENROUTER-SIMULATOR-VALIDATION.md](OPENROUTER-SIMULATOR-VALIDATION.md) for request shapes, candidate snapshots, Harbor trial results and control limitations.

`.github/workflows/verify.yml` provisions hash-locked Mini dependencies and the locked Pi npm graph, then runs canonical tests in a Linux network namespace with loopback enabled. On commit `90a36f50162bdf3f16fb66c2e104d8ba5cf51478`, repository-harness push run `48609711890` and PR run `48609727816` passed; each Linux run logged 70 tests and `LOCAL_GAPS=1` for the maintainer-only license. `pi18-multi-harness-offline` run `48609727488` passed Linux job `149378437178` (16 integration tests) and Windows job `149378437635` (70 canonical tests and offline fixture smoke). `mini-upstream-offline` run `48609727479` passed its test; `jev-offline-contract` run `48609727563` passed 52 tests. These runs used fixture/simulator-only behavior and no provider request. Non-blocking GitHub Actions annotations report Node.js 20 actions forced to Node.js 24.

Harbor 0.28.0 was run locally with a dummy key and the simulator against the two already-controlled public graders. Agent and verifier TLS egress probes were blocked on that local Docker backend, artifacts were collected, and the 8-second timeout trial left no matching containers/networks. This is backend-specific test evidence, not a general sandbox guarantee, model-quality result, provider-cost measurement or RMH ledger integration.

Local Windows evidence on 2026-12-10, using the hash-locked Mini venv and `npm ci` Pi dependencies: canonical `unittest` suite **70 passed**, `probes/mini/test_runtime.py` **1 passed**, `probes/pi/test_joint.py` **16 passed**; the configured offline CLI smoke verified the fixture output, spent `1/5`, used two fixture attempts and ended with `pending=0`. `python scripts/harness.py` reported `LOCAL_GAPS=1` for the maintainer-only project license, with platform controls `UNKNOWN_EXTERNAL`. These local results do not substitute for the Linux network-namespace workflow or hosted CI on the final commit.
