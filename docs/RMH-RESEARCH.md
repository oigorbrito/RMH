# RMH — current research plan and evidence index

Status: exploration, 2026-12-10. This is the sole normative research direction; AGENTS.md governs repository evidence and safety. No provider, model, harness or router is mandatory. Prefer the simplest economically defensible configuration; a single provider is a simplifying candidate, not a constraint. Neither Pi nor any other agent is a mandatory baseline. No arbitrary resolution floor: report the cost/resolution frontier and compare at equal resolution or budget. No paid inference, training or merge without authorization.

## Current gate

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

## Next actions

Recover matched repeated trials from any eligible public source; compare retry vs switch with identical budgets; estimate actionable recovery probability, false escalation, overhead and destination quality. Prioritize model-only and same-model recovery evidence, keep harness-only and joint alternatives contingent on gain. Audit upstream interfaces only for economically viable candidates. No benchmark source is mandatory. Report blockers without stopping independent fronts. No implementation winner or production readiness.

Previous plan is preserved in Git history at commit c3601c29c922b305c260550a8bb0a368ee7746c3 (Pi mandatory baseline and old integration sequence are superseded). Dated CI results in evidence records apply only to their exact commits; check PR #1 head for current CI.

## Mandatory version-freshness gate before synthetic and operational tests (2026-12-10)
Historical benchmarks are evidence for their exact pinned versions only; do not silently transfer scores, costs, compatibility or rankings to newer versions. Before selecting or testing candidates, inventory each harness's latest stable published release, source revision, package digest, release date, interface changes and supported model/provider IDs. Separately record default-branch development versions; do not equate a manifest with a published release. Pi FrontierHarness v1.1 used 1.4.0; user noted 1.8; upstream https://github.com/earendil-works/pi/blob/main/packages/coding-agent/package.json currently declares 1.9.0 (published release not confirmed). OpenAI current efficient-tier candidate GPT-6 Luna, API ID gpt-6-luna, per https://developers.openai.com/api/docs/models and https://learn.chatgpt.com/docs/models ; do not treat it as numerically equivalent to historical GPT-5 mini or assume historical models are unavailable. Apply the same freshness audit to every candidate, not only Pi/OpenAI. Freeze stable versions and exact model IDs/snapshots, effort, provider, pricing date and configuration for each comparison. Synthetic tests must exercise current protocol schemas, capabilities, error handling, accounting and deterministic mocked outcomes, not claim real model quality or CPA. Keep historical replay fixtures unchanged and separate from current compatibility fixtures. Actual model-quality tests require explicit authorization for paid inference; compare old versus new versions only with matched tasks/settings and report version drift. No mandatory provider or harness selected.
