# Imported JEV research — provenance and limitations

These are historical CB Pi research artifacts, not an approved integration. `jev-router.ts` is the original active prototype; the candidate directory contains experimental variants and the available v2 diff. Source and destination SHA-256 values were compared byte-for-byte; see `SHA256SUMS`. The original TypeScript was not adapted to Python.

The audit JSON files are historical offline mock results: v2 22/22, configuration 8/8, integrated offline 16/16. They were not independently rerun for this import. Mocks do not establish real Pi/provider behavior, classifier quality or economic benefit. Tests and economics scripts contain machine-specific absolute paths and refer to local dependencies and data not included here; they are archival rather than portable test suites. No private sessions, authentication files, global configuration or telemetry data were imported. Consequently the economics scripts cannot reproduce original empirical results from this archive alone.

Historical study identified operational errors as an imperfect textual heuristic and noted uncertain classifier availability, cache transition costs, and unmeasured success rate, latency and real economic outcomes. Estimates and catalog prices are not bills. No inference, training, production activation or merge is authorized by this research import.

Scientific reference: Deußer et al., *Evaluating and Benchmarking the System One Model Jev*, arXiv:2609.37647v2, https://doi.org/10.48550/arXiv.2609.37647. Its results do not validate this routing policy.

Secret scanning cannot prove absence of every sensitive value. Raw session checkpoints, session outputs, settings snapshots and authentication material were deliberately excluded. Other possible audit materials and fixtures remain to be inventoried and reviewed before the transfer can be considered complete.
