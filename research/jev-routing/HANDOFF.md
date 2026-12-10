# JEV routing — research handoff

## Scope
Transfer custom routing development from CB Pi to RMH for independent study. CB Pi is configuration-only; do not modify its installation. This branch is experimental, not approved for integration or production.

## Source artifacts to import from the local executor
- `tc-audit/candidate/jev-candidate-v2-applyready.ts` (reported SHA-256 prefix `e005bd70`)
- `tc-audit/candidate/jev-candidate-v2.ts` (reported prefix `a388d22e`)
- `tc-audit/candidate/jev-v2.diff`, candidate tests, composition tests, configuration tests, economic analysis and original backup (reported prefix `05bed21b`).

The actual source and test files were not accessible in this session; do not reconstruct them from this document or claim they have been imported. Obtain exact files from the local executor and verify full hashes. Exclude credentials, private session data and global settings containing secrets.

## Candidate policy reported by executor
- Classify per task with explicit simple/moderate/hard rubric; candidate classifier `openrouter/~typesafe/jev-latest`.
- Select Haiku, Terra or Sonnet; fallback to Haiku on classifier failure with notification.
- Escalate at most once per task based on consecutive failures of the same tool and task difficulty; operational errors must not trigger cognitive escalation.
- Keep model affinity within a task; re-evaluate on new task, with reported confidence thresholds 0.8 for downgrade and 0.5 for promotion.
- Direct requests for summaries/compaction bypass classification in the Pi prototype. Study whether this responsibility belongs to RMH adapters or the harness.

## Evidence and limitations
Executor reported 22/22 policy, 8/8 configuration and 9/9 composition tests passing, with mocked registry/classifier and no real inference. These are not independently reproduced here and do not establish economic superiority. Tool failures are imperfect difficulty proxies. Catalog prices are not actual billing; cache loss and subscription limits matter.

## RMH research plan
1. Import original artifacts with provenance into an isolated research directory.
2. Map the policy to existing RMH classifier/router contracts; avoid importing Pi-specific runtime coupling into the core.
3. Compare with existing fixed, retry, model-only, harness-only, joint and adaptive arms where applicable; preserve existing economic gate and distinguish net value from cost per successful resolution.
4. Validate offline using deterministic mocks, negative controls and existing tests; document uncertainty, classification errors and escalation costs.
5. Keep any operational evaluation gated on explicit authorization, budget, provider and credentials. No real inference, paid compute, training, production changes or merge authorized by this handoff.
