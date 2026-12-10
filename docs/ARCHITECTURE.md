# Architecture

**STATUS: PROVISIONAL**

This file starts intentionally small. It must describe the observed architecture, not the intended architecture.

## Purpose

Research and offline economic evaluation of model/harness decision strategies.

## System boundary

Current repository contains research records, offline economic evaluation, and verification infrastructure. A local OpenRouter-compatible simulator path exercises the pinned Pi 1.8.0 and mini-SWE-agent 2.4.6 SDK adapters. It accepts only numeric-loopback HTTP and a fixed public profile list; no real endpoint, credential, production router, or session migration is enabled. See [OPENROUTER-SIMULATOR-VALIDATION.md](OPENROUTER-SIMULATOR-VALIDATION.md).

## Components

Repository verification scripts, synthetic economic tests, research ledger and an upstream Switchyard offline-test workflow (execution status must be checked separately).

## External interfaces

The only provider-shaped interface is an OpenAI-compatible HTTP simulator bound to numeric loopback. The runtime rejects public/DNS endpoints and installs only a synthetic key in child processes. No real provider endpoint or credential interface is enabled.

## Data flow

Offline evaluation module `scripts/offline_replay.py`: validated task-keyed binary verdicts and rational costs -> fixed and oracle restart totals -> CPA/resolution point frontier. No network or provider calls. Caller must establish source/task/attempt comparability; no live routing.

## Security-relevant trust boundaries

The local simulator URL validator and adapter request guards enforce the tested loopback-only contract; `ProcessRunner` strips inherited environment values and keeps unknown spend unsettled. Neither is an OS sandbox or provider-side financial cap. Harbor 0.28.0 was exercised on one local Docker Desktop backend with allowlist/no-network probes; that evidence does not generalize to other backends. Real provider credentials and endpoints remain unavailable to the current MVP.

## Invariants

- Documentation must not claim the existence of components or controls that do not exist.
- Architecture changes that modify interfaces, trust boundaries, build/release behavior, or dependency topology must update this document.

## Decision log

Record material architectural decisions in version control, here or in dedicated ADR files when the number/complexity of decisions warrants it.

Current research direction: [RMH-RESEARCH.md](RMH-RESEARCH.md). Candidate diagrams and external components are not implemented architecture.

A historical Jev contract probe (`probes/jev/test_contract.py`) uses upstream imports without vendoring or forking. It characterizes session identity and validates probability distributions before routing. Not an integrated runtime.

Offline policy evaluation (`scripts/policy_eval.py`) separates observed signals from hidden grading, measures replacement-policy losses/costs and selects actions from externally supplied estimates. `scripts/mvp.py` adapts that selector to `candidate_runtime.py`; fixture estimates remain synthetic, and simulator requests test SDK transport/accounting without making the selector or estimates operational. This is not a learned model or live provider-facing policy service.

Candidate orchestration `scripts/candidate_runtime.py` injects a runner and policy, reserves per-call caps, executes sequential transitions, records outcomes and fees, and uses fresh execution IDs for clean restart. External spend caps are contractual assumptions, not enforceable by this module alone. No external adapter or production guarantee.

Optional SQLite reservation journal (`scripts/cost_ledger.py`) records calls before invocation and settles known actual spend. Unsettled calls prohibit further reservation; no automatic reconciliation. The historical Jev composition probe connects upstream rule routing to mock agent restart. The newer Pi/Mini OpenRouter adapters are loopback-simulator-only; no real provider adapter or external billing reconciliation is established.

External-process boundary `scripts/process_runner.py` invokes trusted registered executables without shell, passes JSON stdin/stdout, creates per-execution workspaces and strips inherited environment. POSIX timeout cleanup uses process groups; Windows timeout cleanup uses bounded `taskkill /T /F`. This is cancellation plumbing, not an OS sandbox or production agent adapter. Timeout or malformed output leaves unknown spend unsettled.

Mini-SWE-agent 2.4.6 adapter (`probes/mini/adapter.py`) supports fixture mode and a loopback-only OpenRouter simulator mode using the upstream `OpenRouterModel`; it does not accept a real URL or credential. The local agent environment is not a sandbox.

Pi 1.9.0 adapter (`probes/pi/adapter.mjs`) supports fixture mode and the same loopback-only simulator contract using Pi's built-in OpenRouter model/runtime, in addition to its faux-provider fixture. It sends explicit single-upstream/no-fallback routing and checks provider-reported usage in simulation. These paths establish SDK request compatibility against a local server only; no live routing or economic result is claimed. Joint restart probes remain fixture-only.

Pi 1.9.0 is the integration baseline (migrated from 1.8.0). The 1.8 CI-time MCP patches and Codemode replacement are superseded by upstream 1.9.0 and were removed; no MCP subsystem or router change. See PI-BASELINE.md; MCP not enabled by agent fixture.

### Codemode selective replacement
MCP fixes verified at dbc5adf: 48488621601, 48488621556, 48488621632, 48488621548 all green. Adopt published 1.9 Codemode library and matched Codemode/Tool Search host modules in place of 1.8 counterparts; patch outputSchema and inlineBudget only in 1.8 core. No independent discovery implementation or router. Probe enables upstream SDK extension and invokes api() then a real nested fixture tool with scripted model. Pending CI. MCP host extension compatibility, bundled CLI, published-package integrity lock and live token/cost effect are not established; MCP remains disabled in fixture. Mixed package versions intentional, not a supported upstream release.

Historical decision screen (`scripts/decision_screen.py`) evaluates completed-attempt spend, elapsed and execution exception controls against fixed and externally routed arms. It does not add a runtime classifier or provider, and keeps grading labels confined to evaluation. Missing elapsed remains unknown.

Pi fixture adapter now uses native SessionManager.create/open for a completed-turn continuation across processes; no second session implementation. ProcessRunner continuation binds task, config, opaque artifact and running status; this is protocol integrity, not OS isolation. Mini adapter still accepts clean restarts only.

Ledger reservation now also refuses all subsequent reservations for a run with any previously settled per-call cap violation, even if the overall budget remains positive. The decision is derived from the persisted actual and cap, so it survives process restarts and needs no schema migration. It remains a bookkeeping gate; it cannot enforce an external provider's spend.

Pi SDK fixture installation uses a committed npm lockfile; 1.9 backport archive hashes are verified before extraction. This pins the npm fixture graph and downloaded archives, not a supported upstream hybrid distribution or a full Python/environment lock.

Mini and Jev offline probes share hash-verified Python wheel locks in requirements/ (mini lock also feeds Pi joint workflow), scoped to Linux x86_64 and CPython 3.12.16. This does not pin the GitHub runner image or establish provider budget enforcement.

Candidate runtime optionally invokes an injected independent verifier on every completed attempt, including the last; its boolean verdict and cost are recorded on the event. The decision policy receives that verdict and may stop or request a transition. The ledger reserves and settles verifier fees separately. A verifier exception leaves unknown spend pending; inadequate verification budget returns an explicit unverified result. Verifier trust, isolation and provider-side hard caps remain external responsibilities.

Configured entry point `scripts/mvp.py` composes the candidate runtime, ledger, mini/Pi adapters and independent fixture file verifier. Fixture mode remains unchanged; optional `provider_simulation` accepts only the local numeric-loopback simulator and two versioned public model profiles. Real URLs, credentials, unknown provider fields and unapproved profiles are rejected before workspace creation. Policy estimates remain synthetic placeholders; no live provider-facing policy service or production router exists. The fixture verifier exposes only its verdict to the runtime policy; it is not a hidden benchmark label. Simulator adapters support clean starts only, and the local ledger is not a provider hard cap.
