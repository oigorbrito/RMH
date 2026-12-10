# RMH — Routing Models and Harnesses

Research project to minimize total cost per correctly resolved programming task, subject to measured resolution and justified incremental complexity. No mandatory model, provider or harness. Current state: exploration; no operational router or production architecture selected.

## Current direction

[Research plan and evidence index](docs/RMH-RESEARCH.md) is the sole current research direction. [Economic elimination gate](docs/ECONOMIC-ELIMINATION-GATE.md) records paired calculations and decision inequalities. [OpenRouter simulator validation](docs/OPENROUTER-SIMULATOR-VALIDATION.md) records loopback-only SDK and Harbor tests; it does not establish live provider access, a hard spend cap, or operational readiness. Historical evidence is not an implementation mandate.

## Release status

**STATUS: NOT_RELEASED** — research only; no operational user instructions yet.

## Verification

```bash
python scripts/harness.py
python -m unittest discover -s tests -v
```

See [AGENTS.md](AGENTS.md), [architecture](docs/ARCHITECTURE.md), [testing](docs/TESTING.md) and [maturity](docs/MATURITY.md). IMPLEMENTED != EXECUTED, EXECUTED != VERIFIED. No paid inference, training or merge without authorization.
