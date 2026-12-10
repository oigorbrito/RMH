# Published decision-model audit — 2026-12-10

Recomputed directly from AgentDecisionBench, dataset revision f188132349fe95d96990cfb7d5b34f473374efde:
https://huggingface.co/datasets/JevAgentHarness/AgentDecisionBench/tree/f188132349fe95d96990cfb7d5b34f473374efde/shift

DecisionGym-Shift contains 100 simulated customer-service tasks, 1,250 recorded state occurrences and 1,093 distinct questions; independent acceptable tool sets are generated from canonical plans. Existing model answers, no new inference. Task-weighted mean matches authors' scoring; missing/invalid responses count as wrong. Must-ask subset weighted by the 60 tasks with such cases. Exact inputs SHA256 and unrounded metrics in data/agentdecision-shift-audit.json.

| Recorded model | Tool-choice accuracy | Must ask accuracy | Published closed-loop success |
|---|---:|---:|---:|
| Jev 1.13 | 91.8% | 58.3% | 82.0% |
| AgentDecision-4B | 94.9% | 67.4% | 91.5% |
| AgentDecision-0.8B | 95.6% | 93.5% | 82.0% |

First two columns independently recomputed from released predictions and labels. Third column is reported by dataset authors on 200 shifted tasks, not independently rerun. Teacher Jev appears in training provenance; no independence claim for training. Existing 0.8B/4B model answers correspond to e28/e12, not the untrained sl0.8b/sl4b. Self-hosted API-cost fields zero exclude compute; Jev recorded total API cost $0.194001528 for 1,093 distinct questions, not per task or comparable end-to-end CPA. No new training.

These are tool-selection results in simulated support tasks, **not model-switch, harness-switch, or coding-task decision accuracy**. They do not include matched alternate action outcomes or task cost. AgentDecisionBench is useful for evaluating decision interfaces and model behavior; it does not supply the counterfactual decision labels required to choose an RMH router. Jev's external model-routing benchmark has economic outcomes but no per-decision counterfactual labels. Neither is sufficient to decide a winner.

Reproduction: download the five files (corpus.json, occurrences.jsonl.gz, answers_jev.jsonl.gz, answers_e12.jsonl.gz, answers_e28.jsonl.gz) under shift/ from the pinned revision, then run `python -m scripts.agentdecision_audit PATH_TO_SHIFT`. This evaluates recorded predictions; hashes identify inputs. No paid API needed.
