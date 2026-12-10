# RMH configured offline cascade

A single entry point now accepts a configuration, runs original mini-SWE and Pi fixture adapters, independently checks each completed answer and decides whether to stop or restart once. It prints JSON with attempt identities, model/harness, verdict, cost and ledger totals. The example runs mini cheap -> Pi strong; change initial/fallback to the other fixture configurations to use retry, model-only or harness-only actions. An already-correct first attempt stops.

After installing the exact locked SDK dependencies and Pi backports as in .github/workflows/pi18-multi-harness-offline.yml:

```bash
PYTHONPATH="$PWD" python -m scripts.mvp --config examples/offline-cascade.json --run-id demo1 --work-dir /tmp/rmh-demo --node "$(command -v node)"
```

Use a unique run ID per workspace: the durable ledger rejects duplicate IDs. Exit 0 means the final fixture output passed independent verification, 2 means no verified success, 1 means invalid configuration or execution failure. A timeout or malformed result can leave unknown spend reserved; do not retry automatically. Costs are fixture values, not API invoices. No credentials are read or transmitted.

Only Create answer.txt and the two fixture model IDs are accepted. The verifier compares a fixture file with its known answer and must be replaced by an independently configured task evaluator for real workloads. ProcessRunner is not a sandbox and does not enforce actual provider spending. There is no live provider adapter, paid inference, economic optimization, real model/harness switch decision, or production readiness claim. Implementing a real provider requires explicit authorization before any paid call. The selected verifier can have false positives or false negatives; this smoke test proves wiring, not quality.
