> **Evidence record — not current instructions.** The observations, dated CI status, limitations and former next steps below are preserved for provenance. For the sole current direction and updated status, see [RMH research plan](RMH-RESEARCH.md) and [economic gate](ECONOMIC-ELIMINATION-GATE.md).

# Paired harness cascade replay

2026-12-09. Source: https://github.com/KonghaYao/frontier-harness-eval/blob/main/results/eval-data.json, Git blob SHA 00ce29e31de583bfdaf7d1e222f9ca30802b66f4; generated_at 2026-08-22T16:04:57.538734+00:00. Kimi K3, 30 tasks (21 Terminal-Bench, 9 DeepSWE), 12 configurations, 360 records. Downloaded via GitHub connector and parsed directly. Source README https://github.com/KonghaYao/frontier-harness-eval. No model calls. Historical, selection on evaluation data, not independently executed cascade.

## Data eligibility
Only five configurations have numeric cost_first_cold_usd on all 30 tasks: codex, pi-responses, oh-my-pi, kimi-code, exo. Seven excluded for missing per-task costs: dsh-creator (3), claude-code (1), dsh-ptc (3), dsh-standard (3), dsh-minimal (4), opencode (1), hermes (2). Never treat missing as zero. Costs are source first-cold USD proxy, not full infrastructure/human/verifier cost. Confirmed task matching in replay; each record success boolean. No carryover or savings from reuse assumed. Escalation on oracle failure only, independent restart. Pair search 5*4=20. Fixed + pairs point Pareto: Exo, Pi, Pi->Exo, Codex->Exo.

| Strategy | Success /30 | Total USD | CPA USD | Escalations |
|---|---:|---:|---:|---:|
| Exo | 16 | 16.7227377 | 1.04517110625 | 0 |
| Pi | 18 | 43.793379 | 2.4329655 | 0 |
| Codex | 20 | 69.3659265 | 3.468296325 | 0 |
| Pi->Exo | 20 | 53.7930726 | 2.68965363 | 12 |
| Exo->Pi | 20 | 58.6849188 | 2.93424594 | 14 |
| Codex->Exo | 22 | 75.6465345 | 3.43847884 | 10 |
| Exo->Codex | 22 | 83.3802114 | 3.79000961 | 14 |
| Codex->Pi | 22 | 93.1741569 | 4.23518895 | 10 |
| Pi->Codex | 22 | 101.7417765 | 4.62462620 | 12 |

Pi->Exo vs Codex fixed: same number solved, CPA -22.45%; max additional total overhead $15.5728539 or $0.519095/task before CPA equality assuming unchanged success. Codex->Exo vs Codex fixed: +2 solves, CPA -0.86%; max additional total overhead $0.65598465 or $0.021866/task before CPA equality. These are break-even bounds, not verifier performance claims. Order changes cost even with same union of successes. No statistical significance claim.

## Reproduction algorithm
```python
import json,itertools
D=json.load(open('eval-data.json'))
H={h['name']:{t['id']:t for t in h['task_details']} for h in D['harnesses'] if len(h['task_details'])==30 and all(isinstance(t['cost_first_cold_usd'],(int,float)) for t in h['task_details'])}
for a,b in itertools.permutations(H,2):
    assert H[a].keys()==H[b].keys() and len(H[a])==30
    cost=0; solved=0
    for k,x in H[a].items():
        y=H[b][k]
        cost+=x['cost_first_cold_usd']
        if x['success']: solved+=1
        else:
            cost+=y['cost_first_cold_usd']; solved+=int(y['success'])
    print(a,b,solved,cost,cost/solved)
```
Executed equivalent JS against fetched JSON; Python snippet not executed. No project code changed.

## Joint routing and cascade next data
https://arxiv.org/abs/2609.32213 HM-Router reports SWE-bench Verified oracle-normalized accuracy 88.22 vs fixed 86.27 (not raw resolution or CPA); aggregate cost-budget result across six benchmarks is not coding-specific CPA. Repository inaccessible in web lookup. https://github.com/garrytan/g-harness-evals/blob/main/docs/benchmarks/2026-11-16-frontier-shootout/README.md reports 52 common Terminal-Bench 2.1 tasks, 3 attempts per cell, multiple models and harnesses, hidden-test binary grading. Trial shards directory link inaccessible via web. Joint cascade calculation not completed. Need matched repetitions, full metered cost, fixed model/harness controls, same-model retry, and no oracle labels at deployment. No architecture selected; no merge/training/paid API. RMH instructions and required docs read; canonical tests and new CI not verified in this pass.