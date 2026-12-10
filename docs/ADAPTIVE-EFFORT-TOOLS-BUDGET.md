> **Evidence record — not current instructions.** The observations, dated CI status, limitations and former next steps below are preserved for provenance. For the sole current direction and updated status, see [RMH research plan](RMH-RESEARCH.md) and [economic gate](ECONOMIC-ELIMINATION-GATE.md).

# Adaptive effort, tool retrieval and evaluation budgets

Date: 2026-12-09. Evidence: published results and repository landing-page inspection only; no execution, training or paid API. No architecture selected.

## Reasoning Router
https://github.com/robertn702/reasoning-router

Core, Pi extension, OpenCode plugin, proxy and interchangeable classifiers. Repository tree exposes eval, .github/workflows, vitest.config.ts and packages; workflow contents/run status not verified. Published selected GPT-6 Astra SWE-bench examples report 52% output-token reduction on short Flask task and 5–7% on harder tasks, preserving fixed-high successes in selected examples. Not CPA evidence: classifier cost and complete denominators pending. Pi extension Claude-only; Haiku 5.5 absent from supported-model registry; Luna listed for proxy, not Pi. Alpha. Evaluation: https://github.com/robertn702/reasoning-router/blob/main/eval/results/router-consolidated-2026-09-25.md . Pin commit and inspect tests before adoption.

## Tool retrieval
https://github.com/VishiATChoudhary/toolJev — published 612-tool mocked evaluation: lenient correct tool 89% vs 81%, strict 72% vs 75%, relative cost 0.72 vs 1, latency 34 vs 18 seconds, 36 tasks per setup. Strict cost per correct selection ratio = 0.72*0.75/0.72=0.75; lenient ratio=0.72*0.81/0.89=0.655. Not coding CPA. At 87 tools direct calls outperform local variant. Hosted vs local quality differs. See bench/RESULTS.md.
https://arxiv.org/abs/2610.23707 — 14 paired sessions, reported bill reductions up to 40% with unchanged completion; larger sample and implementation audit needed.
https://arxiv.org/abs/2612.12523 — Tool-Prune, 60 tools/79 queries, seven models, reported Haiku 5.5 prompt reductions 87% for TurboQuant; not monetary CPA.
https://github.com/rafae-gill/mcp-tool-rag — reported 92% top-5 retrieval on 1351 requests; retrieval recall not task resolution.

## Adaptive candidate count
https://github.com/RahulPulidindi/adaptive-swe-agent — five-task published comparison, 3/5 baseline and 5/5 adaptive; 7623 vs 5179 tokens per reported success (32.1% reduction). Repository describes git apply --check and format validation; patch applicability is not semantic correctness. Exclude from CPA frontier until grading evidence established. tests directory present; no workflow visible in inspected root. Model artifact and execution unverified.
https://github.com/llmsresearch/AVA — candidate for adaptive sampling/verification; economic coding results not established.
https://github.com/SoroushVahidi/-adaptive-llm-inference — workflow and baseline output directories reported; non-coding transfer unknown.

## Evaluation budget (distinct from agent runtime budget)
https://github.com/JrKrishh/tally — published historical replay on 28 systems/87 SWE-bench tasks: adaptive plan 33.8% of exhaustive tokens, Spearman 0.950; twice per task 41.1%, 0.959. Relative savings 1-33.8/41.1=17.8%. Not runtime CPA.
https://arxiv.org/abs/2611.21515 — HAL 58,197 run-task records; 27/35 Pareto steps statistically unresolved, cost discrepancies up to 11.7x. SWE-bench Mini successive halving $353.62/$5399.89=6.55% of exhaustive evaluation spend at authors' selection target, with advance cost knowledge. Do not assume this oracle in deployment. No equivalence implied by lack of statistical significance.

## Gate
Prioritize paired task-level cost reconstruction, cache accounting, uncertainty intervals and classifier overhead. Runtime budget enforcement remains open; evaluation-budget methods do not solve it. No tests or CI runs independently verified in this research pass. No candidate promoted. No merge. Repository canonical checks not executed in this pass.
