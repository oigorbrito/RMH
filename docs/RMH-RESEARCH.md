# RMH — research gate (2026-12-09)
Goal: minimize total cost per correctly solved programming task subject to an explicit resolution floor. No architecture selected. Pi is the baseline. One provider at a time; no paid inference or training without authorization.
## Evidence ledger
The following are inherited reported results from the conversation, not independently reproduced in this repository. Revalidate source, versions, task IDs, repetitions, effort, tokens/cache, latency and costs before using for a final decision. Missing fields remain unknown.
| Study | Reported observation | Source |
|---|---|---|
| HarnessTax | Pi Luna 76.7%, $0.063/acerto vs Codex 72.2%, $0.093 | https://harnesstax.github.io/ |
| FreeHand | Astra FreeHand 57.1%, $5.85 vs Pi 51.1%, $7.95 | primary source pending |
| Jev | Pi cascade 56.76%, $0.747 vs strong 52.70%, $1.168; cheap baseline missing | https://jevagentharness.github.io/data/tb2.json |
| Switchyard | GLM fixed 74.16%, relative CPA 49.8%; classifier 79.4%, 71.2% | https://docs.nvidia.com/nemo/switchyard/evaluate-and-tune/benchmarks |
| TwinRouterBench | trained UncommonRoute 75%, $0.342 vs Opus 74%, $0.740; cheap baselines missing | https://github.com/CommonstackAI/TwinRouterBench |
| Relay-Router | Luna 67.6%, relative execution cost 5%; Relay 73.8%, 50%; Sol 75.5%, 100% | https://arxiv.org/abs/2612.10269 |
| Kaiserauer | Sonnet $0.099/acerto vs Haiku $0.239 and router $0.129 | https://akaiserauer.com/research/model-routing |
| jev-router | Luna fixed 32/36 vs tuned router 30/36; external judge | https://github.com/FrancoisChastel/jev-router |
| ACRouter | updated GPT-5.4 75%, $0.311 vs router 62.5%, $0.482; noncontemporaneous | https://github.com/mdwoicke/llm-agent-as-a-router |
| RouteMatrix | CARROT 74%, $0.05/task vs Sol 82%, $0.09/task; retrospective | https://arxiv.org/abs/2612.09311 |
| Finding the Right Fit | harness ranking varies by model; paired data pending | https://github.com/liyix/finding-the-right-fit |
| HM-Router | quality routing; monetary implementation unconfirmed | https://github.com/hmarkc/HM-Router |
| Switchyard OpenAI | DeepSWE Luna 212/339; strong-plan/cheap-execute 235/339; Astra 245/339 | https://docs.nvidia.com/nemo/switchyard/evaluate-and-tune/benchmarks |
Other candidates: Switchcraft, FrugalGPT, LLM Routing Engine, Cascade Routing ETH, The Trinity, CodeRouter, OptiFlume. Full provenance and raw data pending.
## Offline gate
1. Pin upstream Switchyard commit and inspect its actual test commands and CI; do not assume a version tag.
2. Run upstream tests without provider credentials; use loopback mock endpoints, block external inference. Record commit, commands, exit status and logs.
3. Verify single-provider configuration, streaming/tool-call fidelity, session isolation, handoff, cache accounting, unknown cost handling and failure escalation. Test both provider protocols independently.
4. Compare Jev and fixed Pi; no custom router implementation.
5. Keep economic tests separate from integration tests. Synthetic fixtures cannot establish real resolution or savings.
Resolution floor remains undecided; report Pareto frontier. No merge without explicit approval.
## Status
Upstream compilation, mock integration and paired dataset analysis not executed. No operational approval. Repository canonical harness and unittest must run before readiness claims.
