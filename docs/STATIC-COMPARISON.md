> **Evidence record — not current instructions.** Dated observations, CI status, limitations and former next steps are preserved for provenance. See [RMH research plan](RMH-RESEARCH.md) and [economic gate](ECONOMIC-ELIMINATION-GATE.md) for current decisions.

# Static audit — 2026-12-09
No new upstream tests executed for this audit. Sources pinned:
- Switchyard v0.4.0: https://github.com/NVIDIA-NeMo/Switchyard/tree/5386e20657a9a5e43bf6e4ba1895c1db5b68ea23
- Jev: https://github.com/JevAgentHarness/JevAgentHarness/tree/f2932199e1ef1d9f089b51d39430c87be0f560b5
- UncommonRoute: https://github.com/CommonstackAI/UncommonRoute/tree/fdf7304834b5230f9073966e6219c469578736be

Switchyard has public Rust workspace, Python, Node/Pi and packaging CI definitions; server tests use loopback mocks. Jev has seven top-level test modules plus research tests; proxy tests cover fallback, streaming, budget, cache and rules. No workflow files found in inspected Jev or UncommonRoute trees; this does not exclude external CI. Jev 0.1.0 alpha uses aiohttp and pyyaml; research Pi extensions target 0.99.2 and include tool gate, stop verification, routing, reflection, memory and compaction. No GitHub releases returned. UncommonRoute 0.7.21 beta declares sklearn, sentence-transformers and xgboost; five runtime assets tracked and declared in package data (3,066,684 bytes total). Test test_v2_assets.py checks deployment without train/holdout data. Spend tests cover per-request, session, hourly, daily limits, not proof of hard concurrent caps. Release API lists v0.7.21 without attached assets; actual PyPI wheel not inspected. Pi integration not documented in inspected README. Exact equivalence of shipped classifier to benchmark winner unverified.

## Paired data recalculation
Source: Jev pinned bench/results/test_flash_lite_per_task.csv and test_codex_openai_per_task.csv. Group by harness and arm, sum all costs including failures, divide by success count. Pair by task ID. One run per arm; no causal or retry guarantee.
| Harness | N | Fixed successes | Fixed total USD | Routed successes | Routed total USD | Both | Fixed only | Routed only | Neither |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Pi |74|39|45.556953|42|31.39374289|32|7|10|25|
| mini-SWE |74|49|67.2838689|47|24.39710333|39|10|8|17|
| DeepSeek |74|49|69.8913235|49|50.47532323|44|5|5|20|
| Codex OpenAI |20|17|3.381866|17|3.16129837|16|1|1|2|
| Terminus-2 |74|20|7.8278961|31|9.96572908|16|4|15|39|
Terminus-2 baseline confounded by timeouts per authors. No cheap-only arm in these CSVs. Next: TwinRouterBench artifact identity and paired data, inspect actual distributed wheels and compare local classifier runtime requirements. No architecture selected.
