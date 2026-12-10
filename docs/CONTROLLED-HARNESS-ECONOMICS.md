> **Evidence record — not current instructions.** The observations, dated CI status, limitations and former next steps below are preserved for provenance. For the sole current direction and updated status, see [RMH research plan](RMH-RESEARCH.md) and [economic gate](ECONOMIC-ELIMINATION-GATE.md).

# Controlled harness economics

Published evidence and recalculated aggregates; not new benchmark runs. 2026-12-09.

## Claw-SWE-Bench
Sources: https://claw-swe-bench.github.io/ ; https://arxiv.org/abs/2606.12344 ; https://thelatestinai.com/papers/2606.12344?density=cards (Table 2 transcription, primary PDF unavailable in this session). GLM-5.1, 350 tasks, three repeats, mean resolved and mean total API cost. Five accessible rows of seven; not complete frontier. CPA=mean total cost/mean resolved, excludes infrastructure and human time.

| Harness | Mean resolved | USD | CPA |
|---|---:|---:|---:|
| GenericAgent | 220.3 | 86 | 0.390377 |
| OpenClaw | 249.3 | 338 | 1.355796 |
| Hermes | 256 | 389 | 1.519531 |
| ZeroClaw | 244 | 391 | 1.602459 |
| NanoBot | 240.3 | 525 | 2.184769 |

GenericAgent CPA 71.21% below OpenClaw; 8.3 pp resolution loss. ZeroClaw and NanoBot point-dominated by OpenClaw in these rows only. Incremental cost per additional mean success GenericAgent to OpenClaw $8.69, OpenClaw to Hermes $7.61; not cascade cost, not causal incremental intervention. No statistical dominance claim. No task-level pairing available here.

Table 1 adapter ablation GLM-5.1: bare 67.7/350, full 249.3/350; apply failures 69.1% vs <1.5%. Treat adapter fidelity as a confound before comparing harnesses.

Repository https://github.com/TokenRhythm/claw-swe-bench root and README inspected: BaseClawAdapter, runner patch collection, Docker isolation, usage hooks, future commit stripping, run_infer.py/run_eval.py, tests directory. Test directory open failed; no workflow directory visible in root; no execution, no pinned commit or artifact identity established. Dataset https://huggingface.co/datasets/TokenRhythm/Claw-SWE-Bench contains task parquet; not equivalent to scored trajectories. Lite80 calibrated on full-set results; not independent held-out evidence.

## Data access correction
https://github.com/SWE-rebench/trajectory-analyzer README states Python trajectory dataset marked private 2026-11-09, 18468 trajectories/110 tasks in its panel; historical 134329 trajectory corpus not released. Do not equate with previously catalogued 27348 dataset rows. Public alternative https://huggingface.co/datasets/ibragim-bad/swe_rebench_07_2026_trajectories . Existing parser.py, extract_metrics.py, multilingual_pipeline.py, config and synthetic tests identified by root/README inspection. No workflow visible; tests not executed. Authors disclose 31/100 rounded cells differed after parser correction. No generated outputs shipped. Reuse candidate only, no approval. Raw paired analysis remains open.

## CI evidence
GitHub connector confirmed commit 9586a6a996e8ec33a8e99aa2b4091aa55b2c735b push run 48434758697 success; pull_request run 48434766485 success; job 148770500262 verify, steps Run repository harness and Run harness tests success. Applies to parent research commit only, not this new document. Switchyard run not verified. No local canonical commands executed in this pass.

No paid API, training, merge, or architecture selection. Next: recover paired scored trials via public shards or a network-enabled offline analysis workflow; verify data hashes and complete cost coverage before reporting CPA.