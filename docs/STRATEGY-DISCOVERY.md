> **Evidence record — not current instructions.** Dated observations, CI status, limitations and former next steps are preserved for provenance. See [RMH research plan](RMH-RESEARCH.md) and [economic gate](ECONOMIC-ELIMINATION-GATE.md) for current decisions.

# Strategy discovery — 2026-12-09
Published evidence screening only; not independently reproduced or operationally approved.
## Compression
https://github.com/daseinlabs/code-compression-bench — Claude Code Sonnet 4.6, 100 SWE-bench Verified tasks, reported solved/CPA USD: Parsec 62/1.45; Caveman 58/2.05; Fermat 55/2.09; Woz 55/2.33; baseline 57/2.58; RTK 54/3.07; Headroom 58/3.66. Audit per-task data, layer repositories, versions, cache accounting and independence.
## Repair scaffolds
https://arxiv.org/abs/2605.27238 EviACT paper reports DeepSeek V4 Pro Verified resolution/cost per task: Agentless 48.8%/0.19, mini-SWE-agent 65.6%/0.05, EviACT 75.6%/0.08. Rounded cost inputs. Also screen PatchPilot, Moatless Tools, OpenHands CodeAct, RepairAgent. Source survey https://www.preprints.org/manuscript/202606.1312/v1.
## Search and recovery
- SWE-Replay https://arxiv.org/abs/2601.22129: up to 17.4% lower cost vs naive scaling, reuse intermediate trajectories.
- SWE-Search https://arxiv.org/abs/2410.20285: 23% relative resolution improvement; economic advantage not established.
- SWE-Xplorer https://acceptodds.com/papers/iclr2027-19671: reported 61.4% at $0.137/task; best-of-1 51.6% at $0.026. Secondary source; primary and code pending.
- SWE-Reasoner https://github.com/yingweima2022/SWE-Reasoner: 32B 46%; training-dependent method, released artifacts claimed.
- SPAR https://acceptodds.com/papers/iclr2027-50758: 70% at 74K tokens; secondary source, monetary cost unknown.
- StopLoss: early failure prediction, primary source pending.
## Negative evidence and benchmark gaps
- https://arxiv.org/abs/2611.22238 Context Has a Price: >20k runs; cache-aware costs can rise with compression.
- https://arxiv.org/abs/2609.32961 Beyond Token Savings: ~35k runs; token reduction can increase latency.
- https://www.microsoft.com/en-us/research/wp-content/uploads/2026/10/CompactionBench_preprint.pdf: production traces, 13.5M sessions, 7.8% compact and account for 44.2% tokens.
- https://github.com/GeniusHTX/SWE-Skills-Bench: 39/49 skills no pass-rate gain.
Next: audit primary repos, CI, releases, raw trajectories and costs, especially Parsec and SWE-Replay. Continue discovery across early stopping, effort control, verification, memory and model/harness selection. No new operational tests or paid inference in this step.
