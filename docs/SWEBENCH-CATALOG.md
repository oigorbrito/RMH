> **Evidence record — not current instructions.** Dated observations, CI status, limitations and former next steps are preserved for provenance. See [RMH research plan](RMH-RESEARCH.md) and [economic gate](ECONOMIC-ELIMINATION-GATE.md) for current decisions.

# SWE-bench catalog discovery
Source https://github.com/SWE-bench/experiments/tree/main/evaluation/verified ; tree SHA fcc2f1f12f0299b330de3e18688bfa29a0a902c5 contains 182 entries. Not 182 unique projects.
Candidates: Live-SWE-agent, Salesforce SAGE, SWE-Fixer, Lingma Agent, R2E-Agent, Co-PatcheR, MCTS-Refine, Learn by Interact, Skywork-SWE, AgentScope, Prometheus, AppMap Navie, Composio SWEKit, Refact Agent, Sonar Foundation Agent. Submission existence only; individual audit pending.
## Recalculated historical baselines
Read all eleven 20260217_mini-v2.0.0_* per_instance_details.json files; each contains 500 records. Sum cost over all records, count resolved=true. No new inference.
| Model | Solved | Total USD | USD/success |
|---|---:|---:|---:|
| Haiku 4.5 high |333|165.46221805|0.496884|
| Opus 4.5 high |384|376.9539985|0.981651|
| Sonnet 4.5 high |357|328.9482492|0.921424|
| Opus 4.6 |378|275.76132225|0.729527|
| DeepSeek 3.2 high |350|223.92324825|0.639781|
| Gemini 3 Flash high |379|177.9820654|0.469610|
| GLM-5 high |364|267.19456811|0.734051|
| GPT-5.2 high |364|236.78350885|0.650504|
| GPT-5 mini |281|23.60060955|0.083988|
| Kimi K2.5 high |354|73.276870372|0.206997|
| MiniMax M2.5 high |379|36.644993922|0.096689|
Historical reported costs, not current tariffs. Cross-provider comparisons are research only, not a recommendation to fund multiple providers. Task pairing and trajectory inspection pending. Live-SWE-agent metadata links https://github.com/OpenAutoCoder/live-swe-agent and https://arxiv.org/abs/2511.13646 ; checked=false. No operational tests, paid API or merge. Next enumerate Terminal-Bench and SWE-rebench catalogs and inspect candidate source/CI/artifacts.
