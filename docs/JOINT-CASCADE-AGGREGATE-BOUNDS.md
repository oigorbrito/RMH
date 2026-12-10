> **Evidence record — not current instructions.** The observations, dated CI status, limitations and former next steps below are preserved for provenance. For the sole current direction and updated status, see [RMH research plan](RMH-RESEARCH.md) and [economic gate](ECONOMIC-ELIMINATION-GATE.md).

# Joint model/harness cascade: aggregate bounds

2026-12-09. Source https://github.com/garrytan/g-harness-evals/blob/main/docs/benchmarks/2026-11-16-frontier-shootout/results/analysis/analysis.json blob 0fa572f056494dece0ed548dcd40a7dabd928c65. Retrieved and parsed via GitHub connector. 6530 records reported across study; only aggregate cells accessible here. Restrict Terminal-Bench 2.1 cells to 156 scored trials (52 tasks x 3); excluded incomplete cells. Historical listed token prices, not total infrastructure costs. Published aggregates, not raw pairing or new benchmark.

Fixed point frontier computed from passes and cost.usd:
| model/harness | passes/156 | total USD | CPA |
|---|---:|---:|---:|
| DeepSeek V4.1 Flash/Pi |119|8.8728|.0745613|
| Sonnet 5.5/Pi |126|22.659|.1798333|
| GPT-6.1 Sol/Pi |133|27.4768|.2065925|
| GPT-6 Astra/Pi |137|159.7872|1.1663299|

Other controls: Opus 5.5/Claude Code 133, $82.9555; Astra/Codex 134, $221.9474; Opus/Pi 125, $68.2178; Sonnet/OpenClaw 112, $36.8981; Sol/Hermes 131, $53.4315. These are dominated point estimates, not statistical conclusions. All high effort; no inference about preferred harness generally.

## Bounds, not measured cascade
Given identical trial keys and nonnegative costs, perfect-failure oracle independent restart yields S in [max(Sa,Sb),min(N,Sa+Sb)], escalation count N-Sa, cost Ca+E where E is cost of B on failures of A. Aggregate E unknown in [0,Cb]. CPA break-even against fixed reference r is E+verification+other incremental cost <= r*S-Ca. These bounds conditional on matching trial keys and additive comparable historical costs; no claim that real verifier attains this. No independence assumption.

| Cascade | escalations | possible successes | fixed reference | maximum incremental spend at lower success bound |
|---|---:|---:|---|---:|
| DeepSeek/Pi -> Sol/Pi |37|133-156|Sol/Pi|18.604|
| DeepSeek/Pi -> Opus/Claude Code |37|133-156|Sol/Pi|18.604|
| Sonnet/Pi -> Opus/Claude Code |30|133-156|Sol/Pi|4.8178|
| Sol/Pi -> Astra/Codex |23|134-156|Astra/Codex|194.4706 (dominated comparator; insufficient for selection)|
| Sol/Pi -> Astra/Pi |23|137-156|Astra/Pi|132.3104|

At 133 successes the first two routes may spend <=$0.50281 per escalation including verification allocation; Sonnet route <=$0.160593. If joint Sol->Astra/Codex reaches 137 successes, use Astra/Pi as frontier comparator, incremental cap $132.3104. Do not report these caps as actual cascade costs. Raw shards link inaccessible via web; attempted paths trials.jsonl and shards/h-s09/trials.jsonl, shards/h-s06/trials.jsonl returned 404 via connector. reproduce.md labels full raw transcripts private; this does not establish public scored records are absent. Joint replay remains pending. No new API, benchmark, training, merge or architecture. Repository instructions read; canonical tests and new CI not verified.