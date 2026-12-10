> **Evidence record — not current instructions.** The observations, dated CI status, limitations and former next steps below are preserved for provenance. For the sole current direction and updated status, see [RMH research plan](RMH-RESEARCH.md) and [economic gate](ECONOMIC-ELIMINATION-GATE.md).

# Budget, stopping and harness Pareto screening

Date: 2026-12-09. Published evidence and aggregate arithmetic, not independent benchmark execution.

## Budget enforcement
https://arxiv.org/abs/2611.21614 — 5835 runs, two open models, three caps; calibrated cap reduces tokens per success about 12x and resolution by 20 percentage points. Disclosure offers no demonstrated improvement over placebo. Token efficiency is not monetary CPA. https://ragen-ai.github.io/bagen/ — budget forecasts optimistic; weak correlation with success; failed-run token savings 28–64% with 1.6–4.2 pp resolution loss across environments, not coding-only figures. Do not rely on agent self-reported remaining budget.

## Stopping
https://arxiv.org/abs/2611.22901 — approximately 6000 runs, eight open models, two scaffolds. Corrected scoring D-prime: preregistered 386-run replication, twice-passed same-patch stopping saves 22.8% cost, loses 1 pp resolution; noninferiority not established. First pass saves 24–31% with loss up to 3.9 pp. Prompt change saves 8.4%. Hidden-test labels used for offline evaluation only. End patch match 4009/4012; intermediate fidelity not guaranteed. For baseline success p, cost ratio 0.772*p/(p-0.01), economic break-even p>0.01/0.228=0.04386, subject to measured loss and costs, no claim of transfer. Preserve test evidence and patch identity; repeated self-tests are not proof of correctness. Code/CI artifacts not audited.

## Harness leaderboard v0.1.16
Primary schema and release counts: https://huggingface.co/buckets/harness-hub/harness-leaderboard/tree/results — 320 cells, 111993 trials, 20 harnesses, 10.2 MB compressed trial table, index SHA256. Public results include costs, cache, effort, task, attempt, provider, version, verdict. Frozen releases available. Excluded infrastructure costs and uncounted attempts must be reconciled for full CPA. Download attempted via curl: DNS failure; web CSV endpoint inaccessible. No individual trials processed. Secondary aggregate table: https://benchsift.nxtaigen.com/benchmarks/harness-leaderboard (Dec 9). Macro resolve rate and average cost may have different weights; ratio below is an aggregate screening proxy, not true trial-level CPA. Point dominance is not statistical dominance.

CSV (name,percent resolved,USD per trial):
```
Copilot,53.2,0.396
OpenCode,52.9,0.362
Kimi,52.3,0.433
mini-SWE,51.9,0.409
Grok,51.7,0.456
DeepSeek,51.3,0.390
Pi,51.1,0.366
ZCode,51.0,0.395
Claude Code,50.7,0.442
Cline,50.4,0.327
Hermes,49.9,0.425
Codex,49.9,0.357
OpenHands SDK,48.1,0.260
oh-my-pi,47.7,0.532
Antigravity,46.8,0.607
OpenClaw,46.4,0.259
Reasonix,46.0,0.369
Qwen,44.6,0.362
fx,43.4,0.401
Mistral Vibe,41.2,0.238
```
Recalculated using c/(r/100), strict Pareto on unrounded ratio and reported resolution: OpenHands SDK 0.540541, Cline 0.648810, OpenCode 0.684310, Copilot 0.744361. Pi 0.716243. OpenCode point estimate 4.46% lower ratio and +1.8 pp vs Pi. Six top harnesses statistically tied on source ranking; no significance claim or closed-model transfer. Do not globally eliminate dominated harnesses.

## Effort controlled within Codex
https://benchsift.nxtaigen.com/harnesses/codex — DeepSeek V4.1 Flash low 68.6%, $0.0536/trial, ratio $0.078134; high 70.9%, $0.0629, ratio $0.088717 (+13.54%). GLM-5.3-Flash low 43.6%, $0.144, ratio $0.330275; high 50.9%, $0.165, ratio $0.324165 (-1.85%). Same caveats as above. Different models can exhibit opposite economic response to effort.

## Next evidence gate
Download frozen trial table and verify hash; group by benchmark/model/effort/harness and common task set, sum metered cost and binary passes including failed attempts, separately disclose infrastructure exclusions; bootstrap by task, not trial; compare fixed policies before oracle cascades; do not treat historical pairing as real deployment. Claw-SWE-Bench (https://claw-swe-bench.github.io/) is independent controlled source, 350 tasks, seven harnesses, three models, three repeats. Investigate its raw records and code. No new architecture selected, no paid API, no training, no merge. Canonical RMH tests not executed; CI status unverified.
