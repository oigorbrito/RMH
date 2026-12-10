> **Evidence record — not current instructions.** The observations, dated CI status, limitations and former next steps below are preserved for provenance. For the sole current direction and updated status, see [RMH research plan](RMH-RESEARCH.md) and [economic gate](ECONOMIC-ELIMINATION-GATE.md).

# Expanded candidate discovery — 2026-12-09
Discovery only, not operational approval. Published claims require provenance, execution/replay distinction, comparable baselines, raw artifacts and CI audit.
- Agent Cost Optimizer: https://huggingface.co/narcolepticchicken/agent-cost-optimizer/blob/29c4a800a2959471fca85da87edb095ecc089474/README.md — 416/500 $86.33 cascade, 391/500 $158.34 frontier, 420/500 $196.77 frontier retry. Verify oracle/replay assumptions first.
- Timeout Cascades: https://arxiv.org/abs/2611.24324 — 36 models, 16.4% GPU-hour reduction full SWE-bench Verified; not API spend.
- Hybrid Coding Arena: https://github.com/RunanywhereAI/hybrid-arena — 1704 rows, 17 tasks, local/cloud strategies; hardware costs and error inclusion matter.
- Learning to Route: https://github.com/lee101/learning-to-route — 27 self-contained coding problems; not repository-agent benchmark.
- SWE-Router: https://github.com/aarora79/agentic-coding-harness-benchmarks — pre-task recommendation, changing results.
- CodeRouteBench: https://github.com/sangfor-ai-infra-research/CodeRouteBench — 2000 requests, 13 routers; reference substitutability not end-to-end task resolution.
- AgentRouter: https://openreview.net/pdf/6b9ccf623ac62f0a2476da7161d0aa044457b4aa.pdf — multi-step tier routing; code and dataset availability pending.
- Agentless: https://github.com/OpenAutoCoder/Agentless — localization/repair/validation, released experiment artifacts.
- AutoCodeRover: https://haifengruan.com/assets/pdf/autocoderover_issta24.pdf — structural search, historical SWE-bench Lite results.
- SWE-agent: historical baseline in AutoCodeRover paper.
Additional dataset: https://huggingface.co/datasets/JevAgentHarness/coding-agent-decisions includes cheap-only dev arms; do not confuse dev with held-out.
Next audit priority: static cascade provenance, timeout policy, artifact inventory, then broaden harness and effort-control search. No new tests requested or executed in this discovery step. No architecture selected.
