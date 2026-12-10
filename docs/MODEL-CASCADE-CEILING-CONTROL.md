> **Evidence record — not current instructions.** The observations, dated CI status, limitations and former next steps below are preserved for provenance. For the sole current direction and updated status, see [RMH research plan](RMH-RESEARCH.md) and [economic gate](ECONOMIC-ELIMINATION-GATE.md).

# Model cascade ceiling control

2026-12-09. Source https://github.com/latitude-dev/coding-agent-benchmark/blob/main/results/results.jsonl blob c8dadddf750e9068ca4aa5aa53935bc799db5792. Retrieved 847 records. README: common TypeScript harness, four tools, 24 steps, pristine test grading, small JavaScript projects with planted bugs; cost from models.dev token prices including cache reads, not infrastructure. Default effort settings, no controlled equal reasoning budgets. No new inference.

## Method
Keep numeric cost and non-tampered records; choose earliest finishedAt for each model/task/trial key (outcome-independent deduplication; later repeated attempts not counted as part of this single-attempt policy). Eight models have 61 distinct keys each, all shared, 18 distinct tasks. Other models have incomplete coverage; excluded. 488 selected records. All eight have 82 original rows each, 21 duplicate keys per model; the 61 keys are not balanced three repeats across 18 tasks. Potential task version/time confounds not audited; descriptive only. Historical cost per selected attempt, not total spend of source experiment. Calculate 8 fixed policies and 56 ordered perfect-failure independent restart pairs. Cost all selected first attempts plus second attempts for first failures, sum successes, CPA total/success. No verifier cost assumed. No new benchmark or training.

| Model | solved/61 | total USD | CPA |
|---|---:|---:|---:|
| gpt-5.6-luna |61|.4260936|.00698514|
| gpt-5.3-codex |59|.85755145|.01453477|
| gpt-5.6-terra |61|1.08785175|.01783364|
| gpt-5.6-sol |61|2.0399165|.03344125|
| claude-sonnet-5 |57|2.19412|.03849333|
| gpt-5.5 |61|3.056487|.05010634|
| claude-opus-4-8 |54|5.923|.10968519|
| claude-fable-5 |28|7.10668|.25381|

No pair beats fixed Luna; seven pairs starting Luna tie with zero escalations. Negative control: ceiling effects make routing unnecessary on this sample. No universal winner, no inference to harder tasks or current model prices. No same-model retry comparison in this pass. Joint harness/model pairing still unresolved: OpenBench has committed data but reported token counts/partial credit and subscription billing are not equivalent to monetary CPA; see https://github.com/minghinmatthewlam/openbench/blob/main/RESULTS.md . Harness Leaderboard public bucket remains preferred source; no individual data fetched in this pass. No architecture, merge, training or paid API. Required RMH docs read; canonical checks and new CI not verified.