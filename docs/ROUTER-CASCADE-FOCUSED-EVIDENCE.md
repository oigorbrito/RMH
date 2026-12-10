> **Evidence record — not current instructions.** Dated observations, CI status, limitations and former next steps are preserved for provenance. See [RMH research plan](RMH-RESEARCH.md) and [economic gate](ECONOMIC-ELIMINATION-GATE.md) for current decisions.

# Router and cascade focused evidence

2026-12-09. Scope: router and/or cascade economics, not harness ranking. Pi is one possible integration environment, not mandatory baseline. Fixed model configurations on identical tasks are economic controls. No architecture selected.

## Databricks Smart Router
https://www.databricks.com/blog/how-we-cut-our-coding-agent-costs-50-production-unity-gateway-smart-router
Vendor publication Dec 8: offline 17-model pool, success 72.6% to 87.6%, cost/task $3.61 to $0.35. Conditional CPA = 3.61/.726=4.97245 versus .35/.876=.39954, reduction 91.96%; assumes cost/task includes all initiated tasks, not independently verified. Randomized crossover nearly 800 engineers over two weeks: reported up to 50% cost reduction, no measurable quality/productivity decline. Do not equate operational savings with measured CPA or offline attainable frontier with deployed policy. Code/weights and individual records not located. Commercial reference.

## Microsoft/GitHub
https://www.microsoft.com/en-us/research/project/switchcraft-model-routing-for-agentic-ai/ — Switchcraft tool-call routing, not binary end-to-end coding CPA. https://arxiv.org/abs/2605.07112. Core public weights not established.
https://github.com/microsoft/best-route-llm — root/README inspected: hybrid_llm, tests, notebooks, train_router.py, results_interpretation.ipynb. Both HybridLLM and BEST-Route in same repo. BEST-Route uses pretrained reward scorer and trained router over model and candidate count; 10k prompts, 8k/1k/1k example splits; published up to 60% cost reduction at <1% quality drop, not agentic CPA. Checkpoint loader supports safetensors and restricted weights-only torch loading; trained routing weights and exact result data not located. Tests directory access failed, no workflow visible in root, no execution. Training not authorized; research reference rather than ready integration.
https://github.github.com/gh-aw/specs/automatic-model-selection-specification/ — draft 1.7.1 Dec 4, provider constraints and explicit model/effort routing. https://github.github.io/gh-aw/reference/adaptive-routing/ — observe mode records outcomes; learning mode permits challenger exploration, history retention and auditable costs. https://github.com/githubnext/gh-aw-router inaccessible; do not claim core open or reusable. https://github.com/github/gh-aw-firewall/blob/main/.github/workflows/test-model-routing.yml inspected workflow definition: digest pins, integration test model-routing.test.ts, live Copilot inference and CLI test, Haiku 5.5 allowlist reference. Workflow not executed here, no run verified. No independent economic outcomes established. Simulated release examples not benchmarks. Provider limitations apply.

## SWE-Router
https://arxiv.org/abs/2607.00053 — mini-SWE-agent; weak GPT-5 mini or DeepSeek V3.2, strong Gemini 3 Pro preview. Execute K weak steps, use trajectory-conditioned Qwen2.5-Coder-7B LoRA value head, continue weak or restart strong. Held-out SWE-bench Verified Route-AUC gains +12 pp and +15.3 pp vs strongest/non-temporal baselines as reported; some thresholds exceed fixed strong resolution. Route-AUC not CPA. No exact per-task costs, weights, code/CI verified. Prioritize temporal signal comparison, not approval.

## Agent-as-a-Router
https://arxiv.org/abs/2606.22902 — ACRouter orchestrator, execution-grounded verifier, online kNN memory. 2919 ID tasks with mixed scoring; 176 OOD agentic tasks, mini-SWE-agent capped 40 steps. Costs estimated from public prices, cache hit rates unavailable; do not convert mixed score to binary success. Official repo https://github.com/LanceZPF/agent-as-a-router inaccessible in web lookup. No artifact or test execution verified.

## Gate
Prioritize comparisons of temporal routing, verification-gated cascades, and task-level predictive routing on matched tasks; require total costs incl classifier, failed attempts, cache and recovery. Existing Switchyard/JevAgentHarness remain candidates; no new winner. No paid API, training, merge or local canonical tests in this pass. No readiness claim.
