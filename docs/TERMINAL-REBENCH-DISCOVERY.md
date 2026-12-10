> **Evidence record — not current instructions.** Dated observations, CI status, limitations and former next steps are preserved for provenance. See [RMH research plan](RMH-RESEARCH.md) and [economic gate](ECONOMIC-ELIMINATION-GATE.md) for current decisions.

# Terminal-Bench and SWE-rebench discovery
Public sources, no new inference.
- https://huggingface.co/datasets/nebius/SWE-rebench-leaderboard-trajectories reports 27348 trajectories, 221 tasks, 30 models, 12 providers, 52 configurations. Raw dataset not downloaded.
- https://hub.harborframework.com/orgs/terminal-bench/datasets/terminal-bench-2?leaderboard=2-0&tab=leaderboard lists NexAU-AHE 84.7%, LemonHarness (multiple) 84.5%, Capy 83.1%, Polaris (multiple) 82.2%, Codex 82.2%. Architecture and cost unverified.
- GitHub directory enumeration: harbor-framework/terminal-bench-2-1 leaderboard/submissions 20 JSON files; harbor-framework/terminal-bench leaderboard/submissions 79 JSON files, includes regrades and multiple dataset versions, not unique projects.
- https://github.com/harbor-framework/terminal-bench-2-1/blob/main/leaderboard/SUBMIT.md specifies >=5 trials/task, errors count zero, public jobs, pinned dataset.
- https://swe-bench-live.github.io/ requires rollout trajectories for submissions since August 2026.
## TB4.1 recorded metrics
Source https://github.com/harbor-framework/terminal-bench/tree/main/leaderboard/submissions ; read four JSON files, metrics fields, 330 trials each.
| File | Successes | Total USD | CPA USD |
|---|---:|---:|---:|
|2026-11-12-4-1-0-haiku-5-5-max-claude-code-regrade.json|132|952.47|7.21568|
|2026-11-17-4-1-0-gpt-6-2-sol-max-codex.json|203|349.16|1.720|
|2026-11-17-4-1-0-gpt-6-2-astra-max-codex.json|205|1409.14|6.87385|
|2026-11-12-4-1-0-minimax-m3-none-mini-swe-agent-regrade.json|25|1149.33|45.9732|
Reported metrics not independently regraded; costs historical; different harnesses confound model comparison. Next enumerate multi-model candidates and public repositories, inspect trial records and pricing methodology. No operational tests, paid inference or merge.
