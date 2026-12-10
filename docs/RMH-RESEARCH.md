# RMH — current research plan and evidence index

Status: exploration, 2026-12-10. This is the sole normative research direction; AGENTS.md governs repository evidence and safety. No provider, model, harness or router is mandatory. Prefer the simplest economically defensible configuration; a single provider is a simplifying candidate, not a constraint. Neither Pi nor any other agent is a mandatory baseline. No arbitrary resolution floor: report the cost/resolution frontier and compare at equal resolution or budget. No paid inference, training or merge without authorization.

## Current gate

The offline close is documented in [OFFLINE-ECONOMIC-VALIDATION.md](OFFLINE-ECONOMIC-VALIDATION.md). A simulator-only OpenRouter adapter path for Pi 1.8.0 and mini-SWE-agent 2.4.6, public model snapshots, local Harbor trials and OpenRouter financial-control review are recorded in [OPENROUTER-SIMULATOR-VALIDATION.md](OPENROUTER-SIMULATOR-VALIDATION.md). These are local/public evidence only: no real provider request, credentials, credit purchase, training or merge. G5 readiness for any real smoke remains NO-GO. Do not start live provider-backed tests or further open-ended discovery without the human approvals and decision-changing hypothesis recorded in the gate documents.

Compare (1) fixed configuration, (2) same-configuration retry or recovery, (3) model-only cascade, (4) harness-only cascade, (5) joint cascade. Same tasks, verifier, versions, effort, attempt budget and cost accounting. A more complex strategy must offer incremental economic or quality value over simpler alternatives; do not globally eliminate a point-dominated harness without examining complementarity. Measure adapter code, dependencies, runtime, state transfer, maintenance and classifier overhead; LOC is not sufficient. Prefer external process or SDK, no mandatory fork, third stage, session migration, initial router or multiple classifiers.

Use historical list prices for observed costs, and separately reprice input/cache/output under uniform within-provider tariffs as a sensitivity scenario. Equal token prices do not imply equal run costs. Do not infer independence of failures, add gains across studies, treat oracle replay as deployment, or treat classifier AUC as success rate. Bootstrap by task and evaluate policies on held-out tasks when possible. Include failed attempts and report missing data explicitly.

## Defensible findings

- [Economic elimination gate](ECONOMIC-ELIMINATION-GATE.md): all 20 historical paired harness cascades, only 1 improves its first-stage CPA (Codex -> Exo, 20 to 22/30; CPA 3.4683 to 3.4385; overhead ceiling 0.02187/task). Pi -> Exo matches fixed Codex at 20/30 with 22.45% lower CPA. No repeated-run control; 1/20 is a sample count, not a probability.
- [Model replay](PAIRED-CASCADE-REPLAY.md): Haiku -> Opus 395/500 vs Opus 384/500; CPA 0.859 vs 0.982. GPT mini -> GPT-5.2 383/500 vs 364/500; CPA 0.414 vs 0.651. Oracle restart only, historical tariffs, not comparable directly to harness replay.
- [Jev paired results](STATIC-COMPARISON.md): external dynamic routing, economic gains in reported arms; mini-SWE loses two successes, Terminus-2 timeout confound, no cheap-only control in the inspected CSVs. No claim of classifier confusion matrix.
- [Same-model recovery](RETRACE-RECOVERY-ECONOMICS.md): published RETRACE approximate CPA improvements with rounded costs; same-model recovery is a required competitor.
- [Verifier economics](VERIFIER-ECONOMIC-GATE.md): theoretical imperfect detection and replacement model; StopLoss early stopping evidence not a validated recovery policy.
- [Joint bounds](JOINT-CASCADE-AGGREGATE-BOUNDS.md): aggregate limits only. No joint switch verified.
- [Integration](ECONOMIC-ELIMINATION-GATE.md): FrontierHarness v1.1 generic 91-line adapter plus Harbor and config; does not implement dynamic switching. Raw v1.1 records not recovered, not a blocker.

## Evidence index (historical, not directives)

- [ADAPTIVE-EFFORT-TOOLS-BUDGET](ADAPTIVE-EFFORT-TOOLS-BUDGET.md)
- [BUDGET-STOPPING-HARNESS-PARETO](BUDGET-STOPPING-HARNESS-PARETO.md)
- [CONTROLLED-HARNESS-ECONOMICS](CONTROLLED-HARNESS-ECONOMICS.md)
- [EXPANDED-CANDIDATES](EXPANDED-CANDIDATES.md)
- [HANDOFF-ROUTING-DECISION-AUDIT](HANDOFF-ROUTING-DECISION-AUDIT.md)
- [HARNESS-DISCOVERY](HARNESS-DISCOVERY.md)
- [HARNESSMARK-AND-RETRY-CONTROL](HARNESSMARK-AND-RETRY-CONTROL.md)
- [JOINT-CASCADE-AGGREGATE-BOUNDS](JOINT-CASCADE-AGGREGATE-BOUNDS.md)
- [MODEL-CASCADE-CEILING-CONTROL](MODEL-CASCADE-CEILING-CONTROL.md)
- [OPEN-VERIFIER-CANDIDATES](OPEN-VERIFIER-CANDIDATES.md)
- [PAIRED-CASCADE-REPLAY](PAIRED-CASCADE-REPLAY.md)
- [PAIRED-HARNESS-CASCADE-REPLAY](PAIRED-HARNESS-CASCADE-REPLAY.md)
- [RETRACE-RECOVERY-ECONOMICS](RETRACE-RECOVERY-ECONOMICS.md)
- [ROUTER-BASELINE-ECONOMIC-GATE](ROUTER-BASELINE-ECONOMIC-GATE.md)
- [ROUTER-CASCADE-FOCUSED-EVIDENCE](ROUTER-CASCADE-FOCUSED-EVIDENCE.md)
- [STATIC-COMPARISON](STATIC-COMPARISON.md)
- [STRATEGY-DISCOVERY](STRATEGY-DISCOVERY.md)
- [SWEBENCH-CATALOG](SWEBENCH-CATALOG.md)
- [TERMINAL-REBENCH-DISCOVERY](TERMINAL-REBENCH-DISCOVERY.md)
- [VERIFICATION-MEMORY-DISCOVERY](VERIFICATION-MEMORY-DISCOVERY.md)
- [VERIFIER-ECONOMIC-GATE](VERIFIER-ECONOMIC-GATE.md)

## Execution plan — active, 2026-12-10

Stop open-ended discovery. Only collect evidence that changes a decision below. Advance independent gates without waiting for a specific dataset. No paid inference, training, operational benchmark or merge without explicit authorization.

| Gate | Work and deliverable | Exit criterion |
|---|---|---|
| G0 Evidence | Freeze source revisions, units, task/attempt keys, scoring, costs, missingness; collect actual repeat records and decision signals where available | Reproducible ledger with source hashes and explicit exclusions; unmatched data never used as paired evidence |
| G1 Offline comparison | Implement a small provider-free replay evaluator; compare fixed, identical retry, timeout, model-only, harness-only and joint restart policies; distinguish oracle from executable policies | Deterministic reports of resolution, total cost, CPA, escalation, Pareto frontier; reject missing cost, duplicate keys, mismatched tasks; uncertainty grouped by task |
| G2 Shortlist | Select non-dominated candidates within comparable pools, tariff sensitivity, retry advantage, decision overhead and integration burden | Candidate matrix with evidence grade, exact release/interface/version, LOC/dependencies/maintenance and remaining unknowns; no mandatory Pi or provider |
| G3 Integration | Reuse the smallest existing runner/proxy/decision interfaces that pass G2; inspect Harbor command adapter, Jev and Switchyard as candidates, not commitments | Current stable version manifest; offline contract tests for launch, isolation, cancellation, tool calls, accounting, retry and replacement/retention |
| G4 Decision policy | Compare deterministic retry/timeout/budget, verifier-gated and available learned policies using only observable signals | Held-out or external measured decision evidence where available; false escalation, failure recall, conditional recovery, policy cost and regret vs simple controls |
| G5 Operational readiness | Assemble minimal candidate stack, reproducible configuration and mock end-to-end smoke; document cost cap and real-test matrix | CI green and local verification, no secret or paid call; explicit provider/model/endpoint/budget authorization before any real inference |

Required data per historical trial: source/version, benchmark/task/attempt, model snapshot, harness version, effort, provider, binary verdict, cost and scope, token categories when available, runtime/timeout, errors, and decision signals when available. Missing tokens prevent normalized repricing, not historical-price replay; missing costs prevent CPA; missing repetition prevents retry comparison. Keep separate eligibility flags. Never replace unknown with zero.

Initial action: implement G1 offline evaluator using exact arithmetic, independent restart semantics and fail-closed matched task keys; test fixed/retry/switch/joint action classification and synthetic fixtures. This is evaluation tooling, not a deployed router or an approval of any architecture. Add task-cluster uncertainty and empirical importers in subsequent work. G0/G2/G4 can proceed in parallel. Report only substantive results or authorization gates.

Previous plan is preserved in Git history at commit c3601c29c922b305c260550a8bb0a368ee7746c3 (Pi mandatory baseline and old integration sequence are superseded). Dated CI results in evidence records apply only to their exact commits; check PR #1 head for current CI.

## Mandatory version-freshness gate before synthetic and operational tests (2026-12-10)
Historical benchmarks are evidence for their exact pinned versions only; do not silently transfer scores, costs, compatibility or rankings to newer versions. Before selecting or testing candidates, inventory each harness's latest stable published release, source revision, package digest, release date, interface changes and supported model/provider IDs. Separately record default-branch development versions; do not equate a manifest with a published release. Pi FrontierHarness v1.1 used 1.4.0; user noted 1.8; upstream https://github.com/earendil-works/pi/blob/main/packages/coding-agent/package.json currently declares 1.9.0 (published release not confirmed). OpenAI current efficient-tier candidate GPT-6 Luna, API ID gpt-6-luna, per https://developers.openai.com/api/docs/models and https://learn.chatgpt.com/docs/models ; do not treat it as numerically equivalent to historical GPT-5 mini or assume historical models are unavailable. Apply the same freshness audit to every candidate, not only Pi/OpenAI. Freeze stable versions and exact model IDs/snapshots, effort, provider, pricing date and configuration for each comparison. Synthetic tests must exercise current protocol schemas, capabilities, error handling, accounting and deterministic mocked outcomes, not claim real model quality or CPA. Keep historical replay fixtures unchanged and separate from current compatibility fixtures. Actual model-quality tests require explicit authorization for paid inference; compare old versus new versions only with matched tasks/settings and report version drift. No mandatory provider or harness selected.

### G3 historical interface probe
Jev alpha 0.1.0 pinned f2932199e1ef1d9f089b51d39430c87be0f560b5, no current stable release established. Default pyproject blob d27fae6a0a7177a60139ec715084113df3c733fc; historical blob d27fae6a0a7177a60139ec715084113df3c733fc. Probe uses pinned upstream code, no actual model/harness current-version compatibility claim. Run upstream mock tests and RMH contract probes under loopback-only network; explicit execution IDs and checked probability/cost boundary are prerequisites, not production integration. Dependency ranges recorded in workflow, resolved versions logged; not a reproducible production lock. G2 historical screening complete for recorded matrices; G2 current shortlist remains conditional. No paid inference or merge.

### G3 evidence / G4 offline decision evaluation
Jev historical probe verified on 54e930b, workflow 48467528419 job 148883240194: 51 passed, loopback only, Python 3.12, aiohttp 3.14.5, PyYAML 6.0.4, pytest 8.4.2. Repository CI 48467528356 success. This qualifies the pinned interface for comparison, not current production. G4 adds a provider-free policy evaluator that prevents policy access to hidden verdicts, accounts for false escalation and lost successes under replacement, and compares externally supplied expected incremental value against cost. It supports completed-attempt restart only; no mid-run timeout savings, no trained estimates, no operational router. Synthetic evidence only; empirical action labels and repeated trials still required. No new API, training or merge.

### G5 candidate runtime smoke (implementation, not operational approval)
G4 canonical CI 48467839528 (26 passed) and Jev CI 48467839689 green on 531f3fd. A provider-free sequential candidate runtime now exposes five transitions (continue/retry/model/harness/joint) plus stop, explicit run identity, clean restart, opaque artifact handle, call reservation and decision fee. The runner and policy are injected; mock tests do not prove actual external adapter or hard provider budget enforcement. Unknown spend aborts without automatic retry; no concurrent/global budget guarantee, no migration or real execution. This is evaluation glue rather than a new coding-agent harness; upstream agent and decision backends remain candidates. Before paid tests: current release/model manifest, actual cap-enforcing adapter, durable cost ledger, explicit endpoint/credential/budget authorization, binary task evaluator and matched retry/fixed controls. No new model training or merge.

### G5 durable accounting and upstream composition
CI 48468179150 (32 tests) and Jev 48468179206 green on 1ba81a9. Added SQLite per-run reservation/settlement journal, persists unknown spend, rejects duplicate run/call identities and records actual overruns. Runtime optionally uses journal before runner and decision calls. Integrated smoke invokes actual pinned Jev RulesBackend/Router, then RMH clean model restart and durable accounting with mocked agent outputs. No actual coding-agent runner, current release compatibility, global budget or provider hard cap proven. Historical probe only. External adapter remains required. No paid inference or merge.

### G5 external process boundary
Prior CI 48468391526 (36 tests) and 48468391524 (52 tests) green at 7a5864c. Added POSIX external-process protocol adapter and tests for clean restart, continuation, timeout, invalid output and durable accounting. This is mock executable plumbing, not a coding-agent integration or sandbox. Real-test authorization checklist and matrix: [OPERATIONAL-GATE.md](OPERATIONAL-GATE.md). No operational readiness claim.

### Current release integration probe
Prior 41cf212 CI 48468805581 and 48468805733 green. Published latest GitHub releases on 2026-12-10: Pi 1.9.0, mini-SWE-agent 2.4.6, Codex 0.175.0; see data/current-candidate-versions.json. Added actual upstream mini-SWE-agent SDK loop with its deterministic model, LocalEnvironment, trajectory, independent fixture grader and RMH external process/ledger composition. No paid inference, no model quality claim, no second actual harness yet. CI must establish execution; no hard provider cap or production sandbox claim.

### User-directed Pi 1.8 baseline
Pi 1.9.0 is the integration baseline (migrated from 1.8.0 after contract audit; the 1.8.0 backports are superseded by upstream). See [PI-BASELINE.md](PI-BASELINE.md); native vs external routing deferred. Previous c9ae4aa CI 48469104938, 48469105228, 48469104923 green. Added actual Pi SDK faux-provider tool execution and joint clean restart from mini-SWE to Pi; pending CI. No source backport yet, no paid inference or merge.


### First selective source backports (historical; superseded by the 1.9.0 migration, see PI-BASELINE.md)
The prior Pi 1.8 joint probe passed 2 tests in 2.16s on 28cd9fd (run 48487522277), canonical 42 tests (48487522225). Adopt exactly the two small 1.9 MCP changes using guarded in-place patching of installed 1.8 dependency, not a parallel MCP implementation. Source OAuth callback e58b47650cab0ff433687365c423ac7f646432f2 -> cb0dc1ce728a697574ad2c797d715f91974c6694; stdio f26c118bb9803630e908b3bd4b423d648ce175e9 -> c1179fc4c499f33112e52fabba8cac44b3b29ca0. Tests exercise malformed callback and valid callback, and spontaneous wrapper exit with helper process. Pending CI. SDK probe keeps MCP disabled; full bundled CLI not patched. No fork. Codemode changes 41579bb, 4d1a0f0, 3b30863 span discovery library and host extensions; cannot use only a package version override to activate the shorter prompt. Defer full host change until a tested replacement of the old extension is available. No parallel tool discovery implementation.

### Codemode selective replacement
MCP fixes verified at dbc5adf: 48488621601, 48488621556, 48488621632, 48488621548 all green. Adopt published 1.9 Codemode library and matched Codemode/Tool Search host modules in place of 1.8 counterparts; patch outputSchema and inlineBudget only in 1.8 core. No independent discovery implementation or router. Probe enables upstream SDK extension and invokes api() then a real nested fixture tool with scripted model. Pending CI. MCP host extension compatibility, bundled CLI, published-package integrity lock and live token/cost effect are not established; MCP remains disabled in fixture. Mixed package versions intentional, not a supported upstream release.

Codemode CI 48489916363 failed at ESM import because the 1.9 Tool Search depends on the new MCP input-schema validator; MCP regression step passed. Import the exact upstream input-schema and index modules from the published MCP 1.9 tarball (source input-schema 9da17b3 -> edeb9ee, index 83ce1ed -> dc8274d), preserving other 1.8 MCP files and previously tested patches. Add nested invalid-name regression. Pending CI; no claim of verified full integration.

### G4 observable historical decision screen
See [OBSERVABLE-DECISION-SCREEN.md](OBSERVABLE-DECISION-SCREEN.md): deterministic post-attempt controls on pinned FrontierHarness and Jev data, no oracle input. Exception recall differs from conditional recovery; actual Jev routed arms remain direct controls. Results exploratory, no winner selected. Expanded Pi/mini clean-restart matrix; CI pending on new commit. Continuation through actual SDKs remains GAP.

G4/G3 update: 2d90449 CI all four green; native Pi upstream example locally exercised unchanged with scripted registry (initial complexity classification, edit-triggered phase change, fallback). See observable decision screen. Native/external policy economics still not comparable without matched real trajectories.

### G4 repeated-attempt evidence and continuation
[REPEATED-TRIAL-DECISION-GATE.md](REPEATED-TRIAL-DECISION-GATE.md): recovered both previously inaccessible public trial-level datasets. Matched repeated controls now evaluated with strict cost coverage and separate charged sensitivity. Retry and model-only remain mandatory comparators; no operational winner without matched observable action outcomes. Pi native persisted session continuation at turn boundary locally PASS; mini durable resume remains GAP. CI required on new HEAD.

Correction to repeated-trial exception screen: failure is partly defined using the same timeout/harness-error signal, so its apparent perfect specificity is tautological, not classifier evidence. See repeated-trial gate correction. Independent decision-time signals and outcomes remain necessary.

G4 decision-model evidence: [AGENTDECISION-INDEPENDENT-AUDIT.md](AGENTDECISION-INDEPENDENT-AUDIT.md) reproduces three published classifiers' tool-selection metrics from pinned prediction records and independent task-plan labels. This benchmark does not label economic model/harness switching; do not substitute its accuracy for RMH action accuracy. No new inference or training.

G4 learned decision policy remains pending independent action and cost evidence. G5 accounting correction: any recorded per-call overrun blocks all further reservations for that run, including after reopening the ledger even if overall funds remain. Local tests passed; new HEAD CI must be checked. Unknown spend and provider hard cap remain separate operational gaps.

G5 reproducibility: Pi 1.8 npm dependency tree now has a committed lockfile and npm ci integrity verification; all three Pi 1.9 backport archives are SHA-256 checked before extraction. These digests pin the downloaded artifacts observed in this run, not an independent upstream attestation. Python dependencies, Jev dependency lock, Node/npm version and full environment reproducibility remain pending. Local tests run; CI pending.

G5 reproducibility update: mini-SWE and pinned Jev probe dependencies now use generated hash-checked wheel locks for Linux x86_64 and Python 3.12; affected workflows select Python 3.12.16. Local clean installations and upstream/adapter tests passed; CI pending. Locks are generated from observed registry metadata, not independent provenance attestations; Node version and runner OS image are not fully pinned, and production environment reproducibility is not claimed. G4 classifier remains pending.

G5 functional verifier gate: optional injected per-completed-attempt verification integrated into sequential runtime, accounted separately via durable ledger, including the final attempt. Policy receives verification result; a fixture validates stop versus conditional joint switch across original mini and Pi SDKs with simulated models. No production verifier, classifier winner, live provider cap or actual CPA is implied. Verify new HEAD CI before reporting completion.

MVP implementation: configured offline entry point composes the existing candidate runtime, cost ledger, mini/Pi fixture adapters and verifier. It now accepts externally supplied, provenance-tagged incremental-success and incremental-cost estimates and selects among stop, retry, model-only, harness-only and joint restart through `choose_action` / `expected_incremental_value`; missing estimates stop conservatively. `examples/offline-cascade.json` deliberately labels its decision inputs synthetic. They test plumbing only, not probabilities, real costs or CPA benefit. The repeated-trial screen compares fixed, retry, model-only, harness-only, joint and signal-triggered adaptive controls on the same task/run pairs with at most one restart; the adaptive recovery estimates are explicitly synthetic, while outcomes and attempt costs are historical replay. It is not held-out policy evidence. The generic runtime can continue only when a runner reports live state; current fixture SDKs are clean-restart-only. See `docs/MVP-OFFLINE.md`. Real provider integration, independent operational verifier, execution isolation and enforced financial cap remain required; CI on current head is required.

Windows timeout cleanup previously skipped one test because `os.killpg` is POSIX-only. The current working change uses bounded `taskkill /T /F` on Windows and locally passes a descendant-process regression; hosted CI is still required on the resulting commit.
