> **Evidence record — not current instructions.** Dated observations, CI status, limitations and former next steps are preserved for provenance. See [RMH research plan](RMH-RESEARCH.md) and [economic gate](ECONOMIC-ELIMINATION-GATE.md) for current decisions.

# Verification, memory and collaboration discovery
Screening of public reported experiments; not independent reproduction.
- https://github.com/zkjzou/SWE-Verifier — MiniMax M2.7 75.47 -> 77.20% at 1.09x cost; DeepSeek V4 Flash 72.60 -> 74.27% at 1.13x cost. Verifies <4% steps. Code/model/data claimed available.
- https://github.com/LacosteEvan/swe-verifier — 100 Lite issues; Haiku 5.5 single 69%, $0.007/task vs Qwen five samples + judge 57%, $0.22/task. Judge contamination flagged by author.
- https://arxiv.org/abs/2611.22901 — early stopping replay ~6000 runs, 8 models, 2 scaffolds; 23% savings replication but noninferiority not established.
- https://doi.org/10.1145/3808148 — TestPrune regression test reuse.
- https://github.com/microsoft/junco — public workflow and solo baseline; quantitative outcome pending.
- https://arxiv.org/abs/2507.23361 — SWE-Exp 41.6% Verified, experience bank.
- https://github.com/ExpeRepair/ExpeRepair — dual memory; leaderboard https://swe-agent-bench.github.io/ reports 60.33% Lite with Sonnet 4.
- https://github.com/SaravananJaichandar/coding-agent-memory-benchmark — world-model-mcp +10.2 points on 49 paired tasks; judge and baseline-derived treatment caveats, treatment raw results absent.
- https://arxiv.org/abs/2609.23570 — VibeMemBench 111 targets, 3634 trajectories; 11/12 memory pairings fail to beat no memory; selected targets favor reference memory.
- https://github.com/thomasjoshi/agents-never-forget — continual learning benchmark; economic results pending.
- https://github.com/masai-dev-agent/masai — 28.33% Lite, <$2/task.
- https://bichengwang.github.io/multi-agents/ — 48 fresh tasks Haiku solo 27 solved $0.061/task, reviewer 29 $0.098, best-of-three 28 $0.17; approximate CPA .108/.162/.291. Unknown cost handling needs audit.
- https://arxiv.org/abs/2611.38759 — SWE-Team-Bench 250 scenarios, workflow completion distinct from executable success.
## Discovery source
https://github.com/SWE-bench/experiments — public submission metadata, resolved IDs, artifact pointers, recorded-output regrading without inference. Use to systematically enumerate candidates and avoid relying only on keyword searches.
No tests or paid inference initiated; no architecture selection. Audit source revisions, raw costs, CI, releases and artifact availability later.
