# RMH configured offline cascade

A single entry point accepts a configuration, runs the original mini-SWE and Pi fixture adapters, independently checks each completed answer and decides whether to stop or restart once. It prints JSON with attempt identities, model/harness, verification, observed fixture costs and ledger totals. `examples/offline-cascade.json` configures fixed, retry, model-only, harness-only and joint alternatives and uses `choose_action` / `expected_incremental_value` with explicitly synthetic, fixture-only estimates. The policy sees only the completed attempt and its independent verification; it does not read the benchmark's hidden final label. Missing estimates conservatively mean stop. An already-correct first attempt stops.

After installing the exact locked SDK dependencies and Pi backports as in .github/workflows/pi18-multi-harness-offline.yml:

```bash
PYTHONPATH="$PWD" python -m scripts.mvp --config examples/offline-cascade.json --run-id demo1 --work-dir /tmp/rmh-demo --node "$(command -v node)"
```

Use a unique run ID per workspace: the durable ledger rejects duplicate IDs. Exit 0 means the final fixture output passed independent verification, 2 means no verified success, 1 means invalid configuration or execution failure. A timeout or malformed result can leave unknown spend reserved; do not retry automatically. Costs are fixture values, not API invoices. No credentials are read or transmitted.

Only Create answer.txt and the two fixture model IDs are accepted. The configured incremental success deltas and costs are synthetic placeholders chosen to exercise economic selection, not measured probabilities or estimates of real recovery. Observed fixture ledger charges are reported separately from those estimates. The verifier compares a fixture file with its known answer and must be replaced by an independently configured task evaluator for real workloads. ProcessRunner is not a sandbox and does not enforce actual provider spending. There is no live provider adapter, no real economic benefit or CPA claim, and no production readiness. The generic candidate runtime supports continuation only when an injected runner reports a live state; the current mini/Pi fixture adapters are clean-restart-only and reject continuation configuration. Implementing a real provider requires explicit authorization before any paid call. The verifier can have false positives or negatives; this smoke proves wiring, not quality.
