# Operational pre-authorization controls — status matrix

Status: **NO-GO for provider-backed use.** This matrix records which controls are implemented and exercised offline. A PASS here means the local control is implemented and a named test exercises it. It never means the provider, the credential, the invoice or the sandbox has been verified. Terms follow AGENTS.md: `PASS`, `GAP`, `UNKNOWN_EXTERNAL`, `NOT_APPLICABLE`.

All checks ran offline with the locked Mini/Pi dependencies, loopback only, dummy credentials and no provider call. The local ledger and the simulator are not provider enforcement.

| # | Control | Local status | Evidence (offline) | Still open (external or human) |
|---|---|---|---|---|
| 1 | Explicit per-call token limits | PASS (local) | `tests/test_request_controls.py::RequestBudgetTests` (output cap must be explicit and unchanged; input preflight refuses before reservation; reported over-limit recorded). Pi sets `maxTokens` from config; Mini sets `max_tokens`. | Input limit is a serialized-byte proxy, not a tokenizer count. Provider-side per-call enforcement not inspected. |
| 2 | Call and attempt limits | PASS (local) | `test_call_count_per_attempt_is_bounded`; `run_task` `max_calls` and `max_request_calls` bounds; simulator tests with `max_calls_per_attempt=4`, `max_attempts_per_task=2`. | No provider-side call quota inspected. |
| 3 | Concurrency limit | PASS (local) | `max_concurrency` must be exactly 1 (`test_construction_rejects_unsafe_configuration`); `test_concurrency_is_one_in_flight_request`. | Provider-side concurrency setting not inspected. |
| 4 | Conservative ledger reservations | PASS (local) | Every request slot reserved before dispatch; `reserve_many` is all-or-nothing under budget (`test_reserve_many_is_all_or_nothing_under_budget`); duplicate sequences refused. | Local ledger is accounting, not a hard cap (see row 10). |
| 5 | Unknown billing blocks reentry | PASS (local) | `tests/test_cost_ledger.py::test_unknown_spend_blocks`; `test_missing_billing_leaves_every_slot_unsettled`; simulator `test_missing_billing_and_incomplete_response_never_verify`. | Reconciliation with real invoices not performed. |
| 6 | Credential isolation | PASS (fixture and simulator path) | `ProcessRunner` builds a minimal child env (`test_environment_not_inherited`); Mini scrubs non-allowlisted env; both adapters use only the dummy simulator credential. | `ProcessRunner` is not a sandbox. No credential store, rotation or revocation was exercised. |
| 7 | False-canary secret regression | PASS (local) | `tests/test_credential_isolation.py`: canary in parent env never reaches any provider request, workspace file, ledger, result, or Mini child environment dump. Negative control proves an inheriting child exposes the canary; positive control proves the dump captures `SYSTEMROOT` and the adapter's own dummy key. | Covers only canary strings this repository injects. Not a secret-scanning of real logs. |
| 8 | Harbor with exact snapshot | **GAP** (not executed in this session) | Harbor 0.28.0 was run earlier, locally, with the simulator; that record is historical (`docs/OPENROUTER-SIMULATOR-VALIDATION.md` §5). In this session `harbor` is not installed and the Docker daemon is not running; no repo test drives Harbor. | Re-run needs Docker and task images (network pulls). Not offline-executable here. No repo-recorded Harbor snapshot pin in `data/current-candidate-versions.json`. |
| 9 | Simulated reconciliation | PASS (local) | `tests/test_request_controls.py::ReconciliationTests`: reconciling billing settles each slot; missing billing refused; extra requests refused; a request-limit violation is recorded and permanently blocks the run. Simulator tests compare per-request costs with reported totals. | Not reconciled against any real provider invoice. |
| 10 | Provider-enforced total cap | **GAP** | Documented as absent in `docs/OPERATIONAL-GATE.md`. The local ledger is explicitly not a provider cap. | Human action: provider or key limit must be configured and inspected. |
| 11 | Unauthorized operational manifest | PASS (local) | `scripts/operational_preflight.py` classifies `examples/operational-preflight.template.json` as `NOT_AUTHORIZED` and exits 2 (`tests/test_operational_preflight.py`). The MVP rejects manifest fields passed as settings (`ManifestNotLoadedTests`). A complete placeholder manifest yields `COMPLETE_NOT_EXECUTED`, which still does not execute. | Human authorization record, approver, and real values are not provided. Execution path for a real provider does not exist in this repository. |

## Hosted CI evidence (HEAD `b6dcb55`, branch `research/offline-economic-gate`, PR #1 draft)

| Workflow | Run | Result | What actually executed (from the job log) |
|---|---|---|---|
| repository-harness (push) | 48658825833 | success | `Ran 103 tests`, `OK (skipped=1)`; the skip is the Windows-only `taskkill` test. Includes canary, reconciliation and manifest tests. |
| repository-harness (pull_request) | 48658825833 | success | Same job, PR event. |
| pi18-multi-harness-offline / probe (Ubuntu, `unshare --net`) | 48658835382 | success | Pi 1.9 MCP regressions passed (OAuth callback and the `/proc` stdio branch); Codemode regressions passed; native Jev policy PASS; `16 passed` joint probe; MVP JSON assertion step. |
| pi18-multi-harness-offline / windows-mvp | 48658835382 | success | `Ran 103 tests`, `OK`; MVP smoke `verified`, spent `1/5`, `pi@1.9.0`. |
| mini-upstream-offline | 48658835204 | success | `1 passed` (real mini-SWE-agent loop, offline). |
| jev-offline-contract | 48658834996 | success | `52 passed` (upstream Jev and RMH probes, loopback only). |

What this does not establish: the stdio regression was not shown to fail on pristine 1.8.0 under Linux (only the OAuth part was run against pristine 1.8.0, and it fails there). On Windows the `/proc` check passes vacuously, so the stdio fix is supported only by the Linux CI run. Docs-only follow-up commits do not match the path filters of the pi18, mini and jev workflows, so those workflows show no run for them; their code evidence is the run list above.

## Limitations that remain outside this repository

- Real provider, endpoint, credential, live model snapshot and tariff are not approved or inspected.
- Provider-side total cap, key limit, credit balance, concurrency and invoice reconciliation are not verified.
- Sandbox egress and artifact custody for a real task run are not established. CI `unshare --net` checks only the CI runner.
- Harbor re-execution with exact pins and Docker is not established in this session.
- Hosted GitHub Actions results are recorded only for the commit they ran on.

## GO / NO-GO

- **Technical (offline) GO for merge review of the offline controls**, conditional on the hosted CI for the published HEAD being green (see `docs/PI-BASELINE.md` and the CI record in the final report).
- **Operational NO-GO.** Provider-backed use is not authorized. Items 8 and 10 are GAP; items 6 and 11 remain bounded by the human steps below.

## Human authorizations still required

1. Select a provider and endpoint; approve model IDs, snapshots and tariffs.
2. Provide a credential through the approved store, and approve its scope and revocation.
3. Configure and inspect a provider-side total spend cap and concurrency setting.
4. Approve the task subset, verifier, sandbox and artifact custody.
5. Record maintainer approval in the preflight manifest, outside this repository's examples.
6. Authorize any paid inference, training or merge. None is authorized by this document.
