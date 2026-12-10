# OpenRouter simulator integration and operational gate

**Status: simulator-only technical integration; NO-GO for any real provider request.** No OpenRouter inference, credentials, credit purchase, training, or merge was authorized or performed. Public catalog and documentation are evidence about advertised interfaces/prices only, not account configuration or service guarantees. This document adds neither a model-quality benchmark nor an economic winner.

## 1. Scope and fail-closed configuration

`python scripts/mvp.py` preserves the fixture path and adds `provider_simulation` only for a local OpenAI-compatible simulator. `scripts/openrouter_config.py` accepts plain HTTP to numeric loopback (`127.0.0.1`/`::1`), an explicit port, and exactly `/api/v1`; it rejects DNS names, remote IPs, non-HTTP schemes, URL credentials, query/fragment, and other paths. Only the two dated profiles below are accepted. Unknown external endpoint/credential settings are rejected before workspace creation. The simulator receives only the synthetic key `rmh-local-simulator-no-secret`; adapters do not read an OpenRouter key from the environment or profile file.

Provider routing is pinned to exactly one upstream:

```json
{"order":["<upstream>"],"only":["<upstream>"],"allow_fallbacks":false,"require_parameters":true,"data_collection":"deny"}
```

No model-router selection or plugin is requested. Pi's model runtime has model networking disabled except that the cloned model instance is pointed to the validated loopback URL. Mini-SWE-agent's fixed OpenRouter URL is overridden only on the adapter instance. The current MVP still has no real-provider adapter or live mode. Local reservation/ledger checks are not provider-side spending limits; `ProcessRunner` is not a sandbox.

## 2. Public candidate snapshots (not quality winners)

Catalog and endpoint metadata were fetched without authentication from the OpenRouter model and endpoint APIs at **2026-12-10 15:09 UTC**. The full JSON snapshots are retained by digest in `data/openrouter-profiles-2026-12-10.json`. General intelligence indexes were captured from the exact Artificial Analysis model pages at **2026-12-10 16:49:25 UTC**. Neither page supplied a coding-specific index for these profiles.

| Simulation role only | Model ID → canonical snapshot | Pinned upstream | Advertised price per token (USD) | Context / tools | Public general-index evidence |
|---|---|---|---|---|---|
| Lower-price candidate | `upstage/solar-mini-4-5` → `upstage/solar-mini-4-5-20261125` | Upstage (`upstage/zdr`) | prompt `$0.00000001`; completion `$0.00000004`; cache-read `$0.000000001` | 524,288 / yes | Artificial Analysis Intelligence Index 24, rank 18/43; coding index unavailable |
| Higher-index candidate | `openai/gpt-6.2-astra` → `openai/gpt-6.2-astra-20261117` | OpenAI (`openai`) | prompt `$0.000008`; completion `$0.00004`; cache-read `$0.0000004`; cache-write `$0.00001` | 1,050,000 / yes | Artificial Analysis Intelligence Index 62, rank 3/105; coding index unavailable |

GPT-6.2 Astra has a catalog long-context price override from 272,000 prompt tokens: prompt `$0.000016`, completion `$0.00006`, cache-read `$0.0000008`, cache-write `$0.00002` per token. The provider, snapshots, prices and index values are dynamic public observations, not a frozen contract or account quote. The intelligence index is not coding-agent evidence. These two profiles are a transparent price/general-index contrast for protocol testing, not a claim of best value, quality, suitability, or economic superiority.

Source URLs and SHA-256 values:

- OpenRouter catalog: `https://openrouter.ai/api/v1/models`; observed `2026-12-10T15:09:17Z`; SHA-256 `9860321f5167ce347db9132ba495cc062c6a206ff4e41509fef8c1003ffdb496`.
- Solar endpoint: `https://openrouter.ai/api/v1/models/upstage/solar-mini-4-5-20261125/endpoints`; SHA-256 `0bf05ca895e3633a52c4d2bfa2b03fd1ec26c6a60a1925a104130f9c8151ba47`.
- GPT endpoint: `https://openrouter.ai/api/v1/models/openai/gpt-6.2-astra/endpoints`; SHA-256 `82e1567ddb61e6172495ba1a168b0610ef4c7f1cd0e94d6743a970211c2be8c9`.
- Solar Artificial Analysis page: `https://artificialanalysis.ai/models/solar-mini-4-5`; SHA-256 `300cc811d06a4a8298af543273efe4e459e2b5a1dea6a6515ab5ed19bed46a24`.
- GPT Artificial Analysis page: `https://artificialanalysis.ai/models/gpt-6-2-astra`; SHA-256 `db212f9a8f1de052219f17185c1433bb617e0f20a7f8e69970a987d188d6c393`.

## 3. Native SDK contracts and observed request shape

- **Mini-SWE-agent 2.4.6:** `probes/mini/adapter.py` instantiates the upstream `OpenRouterModel`, supplies its native `provider` parameter, and runs the actual agent loop. The user-facing profile key is the catalog alias, but `model_name` sent in the request is its dated `canonical_slug` snapshot. Only the instance URL is redirected to the simulator. SDK retries are stopped after the first attempt; provider-reported cost and `is_byok:false` are required. Request body in the scripted run had `messages`, `model`, `provider`, `tools`, and `usage:{"include":true}`; it was non-streaming and included neither `max_tokens` nor `max_completion_tokens`.
- **Pi SDK 1.8.0 (historical run; the adapter now asserts 1.9.0):** `probes/pi/adapter.mjs` asserts the installed package version and invokes the native OpenRouter model through `ModelRuntime`. The cloned model's `id` is the profile's dated `canonical_slug`; it also has the loopback `baseUrl` and native `compat.openRouterRouting`. Runtime networking is disabled, no plugins are loaded, and a request guard covers both `stream` and `streamSimple`. The agent uses `streamSimple`. Its scripted request had the canonical snapshot in `model`, `stream:true`, `stream_options.include_usage:true`, and `max_completion_tokens:128000`.

These observations are specific to the pinned SDK versions and simulator fixtures. Both native adapters submit the profile's dated canonical slug in the outbound `model` field; the public catalog records it alongside the mutable catalog alias. The local server proves what each SDK sends, not that OpenRouter accepts those snapshot slugs for live inference; no such request was made. The Mini request has no explicit output-token bound. Pi's 128,000-token default is not an approved limit. At GPT-6.2 Astra's advertised completion price it would imply up to `$5.12` output cost at the standard rate or `$7.68` at the long-context rate, excluding input; this is arithmetic from the configured token bound, not an observed charge. A token count cap is not a dollar cap and does not bound input cost.

Usage normalization exercised input, output, cache-read, cache-write, reasoning tokens and provider-reported cost where present. Unknown/missing billing is not treated as zero: the adapter fails, the reservation remains unsettled, and further work is blocked. Harbor's aggregate token fields use different cache-category semantics and are not reconciled into the RMH ledger.

## 4. Local simulator matrix

`tests/test_openrouter_simulator.py` uses a scripted local HTTP/SSE server and the original SDKs. The suite was run in the locked temporary Windows Python environment with Mini-SWE-agent 2.4.6 and Pi npm dependencies 1.8.0: **7 tests passed in 38.603s**. The server binds numeric loopback; the only Authorization value is synthetic. The test scenarios cover:

- both catalog aliases through both SDK adapters; the outbound `model` is asserted to equal each dated canonical snapshot, with exact upstream, `only`, `allow_fallbacks:false`, required parameters, no plugin, dummy Authorization, tool calls, usage and provider cost. The result record includes `model_snapshot` per attempt;
- input/output/cache/reasoning usage normalization and incomplete output handling;
- HTTP 402, 429 and 503 with one attempt and unknown/unsettled spend;
- HTTP-200 SSE with a provider 429/error event (`finish_reason:"error"`), exactly one Pi request, and unsettled spend;
- missing billing/provider cost, process timeout, and fail-closed rejection of DNS or non-loopback endpoints before workspace creation.

One earlier focused invocation used system Python 3.12 without Mini-SWE-agent and failed before sending any request; this was an interpreter/dependency mismatch, not a simulator response. The correct hash-locked venv passed. The full canonical suite and current Windows/Linux-equivalent verification are recorded separately below when executed; hosted CI for this working tree is not implied by the local pass.

## 5. Harbor local trials with only the simulator

Harbor `0.28.0`, source commit `2bcc934e30ef8f722d648b291c7e8a23449c4901`, was exercised locally using Mini-SWE-agent 2.4.6 / LiteLLM's OpenAI-compatible interface pointed to the simulator. The agent got a dummy `OPENROUTER_API_KEY`, the exact provider restriction and no SDK retries. The public Terminal-Bench source was pinned at `d67599388f60e132642ea8b428f31a2f7e3268cc`; public task versions were 2.4.0. The test runs used the already validated graders described in [OFFLINE-ECONOMIC-VALIDATION.md](OFFLINE-ECONOMIC-VALIDATION.md). No live model or real endpoint was used.

| Local trial | Observed result | Scope / limitation |
|---|---|---|
| `rmh-sim-v4-session-window-debug` | reward 1.0, 10/10; two simulator requests; exact Solar/Upstage-only route | Agent TLS/HTTP probe to unlisted `example.com` blocked (`SSLEOFError`). |
| `rmh-sim-v4c-cargo-flight-dispatch` | reward 1.0, 40/40; two simulator requests; exact Solar/Upstage-only route | Artifact `dispatch.py` contains the probe marker as a Python comment; external request blocked (`SSLEOFError`). |
| `rmh-sim-verifier-probe-session-window-debug` | reward 1.0, original grader 10/10 | Only a temporary copy of the test script was instrumented; probe logged `HARBOR_VERIFIER_EGRESS=BLOCKED:SSLEOFError`. Not benchmark evidence. |
| `rmh-sim-timeout-session-window-debug` | `Agent execution timed out after 8.0 seconds`; one simulator request, no retry; usage/cost null as expected | Simulator delayed 30 seconds. Docker inspection found no matching containers or networks after the trial. |

Successful Harbor results recorded `n_input_tokens=240`, `n_cache_tokens=20`, `n_output_tokens=28`, and `cost_usd=0.000002`, with verifier mode `separate`. Those are simulator-provided values, not provider billing; Harbor was not wired to the RMH ledger. The timeout result correctly has null usage/cost. The Harbor trials used the catalog alias `upstage/solar-mini-4-5` in the simulator request; they validate the Harbor orchestration/isolation path but do not prove that Harbor sent the dated snapshot slug. The native SDK simulator tests separately assert canonical snapshot IDs. Egress and process-cleanup evidence is limited to this Docker Desktop backend and the probed destinations; it is not proof of all possible egress paths, every backend, or a production sandbox.

Trial records and artifacts are local and untracked under `C:/Users/igorb/AppData/Local/Temp/rmh-harbor-openrouter-trial/results/`; request capture: `C:/Users/igorb/AppData/Local/Temp/rmh-harbor-openrouter-trial/harbor-results.json`. The Harbor Docker egress sidecar in the audit clone had CRLF working-tree shebangs despite LF Git blobs (`core.autocrlf=true`). A temporary normalized sidecar context was used; no Harbor source or benchmark task source was edited. Its image ID was `sha256:6b1ef789a93e94ce734e0c1daabb464034624bb9439004920dc3bdf90b9eb1db`. Harbor is not added as a dependency and has no RMH ledger/invoice integration.

## 6. OpenRouter financial controls: documented behavior vs account evidence

Public documentation reviewed without authentication on 2026-12-10. The Limits page `https://openrouter.ai/docs/api_reference/limits` reported `lastModified=2026-12-03T22:23:28.411Z` (HTTP `Last-Modified: Thu, 10 Dec 2026 17:24:49 GMT`). The fee terms were checked on `https://openrouter.ai/docs/faq` (HTTP `Last-Modified: Thu, 10 Dec 2026 17:04:01 GMT`); the FAQ says fees are added above purchased credits and gives the `$10.80`/`$10.50` examples below.

- `GET /api/v1/key` can return key `limit`, `limit_reset`, `limit_remaining`, `include_byok_in_limit`, `budgets` and `effective_budget`. It requires a key. **No key endpoint was called; no key settings or account values were inspected.**
- `GET /api/v1/credits` requires a Management API key. **It was not called; balance and account spend state are UNKNOWN_EXTERNAL.** No credential was used.
- The docs describe pre-request in-flight estimates based on prompt tokens and allowed completion tokens (`max_tokens` when present, otherwise a fixed request estimate); image/video estimates may also apply. Plugin/request fees may be excluded. A hold is retained while work is in progress and reconciled after completion. In-flight budgets are described as a fraction of balance up to a fixed ceiling, but the fraction/ceiling and this account's settings were not verified. An already-dispatched request may finish after a workspace budget is reached, so actual spend may slightly exceed it. Thus these docs do not establish a guaranteed total-spend ceiling for RMH.
- OpenRouter may return 402 for in-flight budget or credit exhaustion; 429 may represent provider/platform rate limiting. Default routing can fall back, which is why RMH pins both `only:[upstream]` and `allow_fallbacks:false`. The local suite includes HTTP 402/429/503 and HTTP-200 streaming 429 handling. It does not establish account-specific limits or prove OpenRouter billing behavior.
- No provider-specific per-token throughput ceiling or configured limit was established. `max_completion_tokens` is a request output bound, not a dollar cap. Mini's request has no explicit output limit; Pi currently sends 128,000. Local per-task reservations cannot constrain an already-dispatched external request.
- Public PayGo purchase documentation/FAQ quoted a 5.5% card fee with `$0.80` minimum and a 5% crypto fee with no minimum; a `$10` credit example costs `$10.80` by card or `$10.50` by crypto, before tax. **No purchase was made.** BYOK fees are plan-dependent and not applicable to these intended hosted-upstream routes.

| Control | Evidence status |
|---|---|
| Exact upstream / no fallback / no model routing | **PASS in simulator request bodies only**; does not prove remote account execution. |
| Key limit, remaining balance, workspace/key budget | **UNKNOWN_EXTERNAL**; no authenticated account query or configuration. |
| Credits/balance and purchase fees | Public fee rule documented; balance **UNKNOWN_EXTERNAL**; no purchase. |
| In-flight/concurrency overrun | Public docs describe holds and potential post-dispatch overrun; no exact bound or account setting verified. **Not a hard-cap guarantee.** |
| Per-call output token limit | **GAP**; Mini omits it, Pi defaults to 128,000; no limit authorized. |
| Provider-enforced total cap / invoice reconciliation | **GAP**; local ledger is not provider enforcement and no invoice reconciliation occurred. |
| Real credentials / paid inference | **NOT AUTHORIZED / NOT PERFORMED.** |

## 7. Verification and remaining gates

On 2026-12-10, the Windows hash-locked environment passed the canonical suite (70 tests), Mini upstream runtime test (1), and Pi/Mini joint fixture integration (16); the configured fixture CLI smoke verified successfully with spend `1/5` and no pending ledger entries. The snapshot-pinned focused simulator suite passed 7 tests in 38.603s. On commit `90a36f50162bdf3f16fb66c2e104d8ba5cf51478`, `repository-harness` push run `48609711890` and PR run `48609727816` passed; each Linux run logged 70 tests in the loopback-only namespace and `LOCAL_GAPS=1` for the maintainer-only license. `pi18-multi-harness-offline` run `48609727488` passed Linux job `149378437178` (16 integration tests) and Windows job `149378437635` (70 canonical tests and fixture smoke). `mini-upstream-offline` run `48609727479` and `jev-offline-contract` run `48609727563` passed; Jev logged 52 tests. All workflows are simulator/fixture/offline contract tests; none contacted a real provider. MFA/least-privilege/branch protections remain `UNKNOWN_EXTERNAL`. Non-blocking Actions annotations report Node.js 20 actions forced to Node.js 24. No CI result authorizes live traffic.

**GO/NO-GO: NO-GO for a first real smoke.** Before any real request, human approval and observable evidence are still required for: provider and exact snapshots; endpoint and tariffs; credential provisioning and rotation procedure; key/balance/workspace settings; provider-enforced maximum spend including in-flight behavior; per-call input/output token bounds, timeout, concurrency and retries; task subset and independent evaluator; production sandbox/egress/artifact custody; invoice reconciliation; and a preregistered matched-budget protocol with approved amount and sample. No license decision, paid inference, training, or merge is made by this integration.
