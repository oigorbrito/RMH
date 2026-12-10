# Pi baseline and selective backport decision

## Current baseline: Pi 1.9.0 (migrated from 1.8.0)

Migration performed after auditing the published 1.9.0 packages against the 1.8.0 baseline. Only the probe in `probes/pi` changed; the globally installed Pi was not touched.

### Evidence
- npm `dist-tags.latest` = `1.9.0`; highest published `1.9.x` = `1.9.0`.
- `npm pack` tarball SHA-256 (1.9.0): coding-agent `1e73d83e8bf69887893a3beafc0e5facf2f254772f971cd34ea8767b192f6bdd`, codemode `1dae315fb38f97209772bf3dd2ea0c9a0e6c251291530a98b36160655ba7d7f6`, mcp `63d5fc287c34fc2137ef0ae2e6c718dec08d281c9536718fdb88e322c6d4c066`, ai `dc9c4beb852d9b97cc99a53c9950d6f7d353e30cb2bc55de8690180af66b0b5c`.
- `probes/pi/package.json` pins exactly `pi-coding-agent`, `pi-ai`, `pi-mcp` at 1.9.0. `package-lock.json` changes only 8 `@earendil-works/*` entries (1.8.0 -> 1.9.0); no package added or removed. `protobufjs` postinstall was already present in 1.8.
- Contract audit (1.8.0 vs 1.9.0 dist): the SDK symbols used by `adapter.mjs` (`createAgentSession`, `ModelRuntime`, `SessionManager.create/open/inMemory`, `registerNativeProvider`, `refresh`, `getModel`, `getSessionFile`, `dispose`) are present. `sdk.ts`, `virtual-models.ts`, `session-manager.ts` and the `jev-router.ts` example are unchanged, so the offline native Jev policy test is unchanged. Changes that matter: `ProviderModelConfig` now exports `rank`/`label`; `getAllTools()` reports `outputSchema`; Codemode `api()`; `codemode.inlineBudget` default 0.

### Backport dispositions (1.9 upstream now equivalent)
- MCP OAuth callback non-URL request -> 400: present upstream. Removed `apply-mcp-backports.mjs`. Check: pristine 1.8.0 fails `test-mcp-backports.mjs` (`ERR_INVALID_URL`); 1.9.0 passes unpatched.
- MCP stdio cleanup of wrapper/helper after spontaneous exit: present upstream (`killProcessTree` on unexpected close). The regression check uses `/proc` and only verifies the helper's death on Linux; on Windows it passes vacuously (ENOENT branch). Authoritative verification is the Ubuntu CI job.
- Codemode library, matched host modules, MCP input-schema validator, `outputSchema` and `inlineBudget: 0`: present upstream. Removed `apply-codemode-backport.mjs` and `backports.sha256`. Check: pristine 1.8.0 fails `test-codemode-backport.mjs` (`isMcpInputSchemaDeclarable` missing); 1.9.0 passes unpatched.
- `ProviderModelConfig` typing: fixed upstream; no local copy existed.
- Native Jev routing: unchanged; still not activated by RMH.

The two regression scripts are kept as tests of upstream behaviour, not as patches.

### Defects corrected during migration (in uncommitted work already in the tree)
- `probes/pi/adapter.mjs`: `Number(req.cap)` returns NaN for fraction strings such as `1/1000`, so every Pi simulator run was rejected. Now `rationalNumber(req.cap)`.
- `probes/mini/adapter.py`: environment scrub compared mixed-case `SystemRoot` against upper-case Windows keys, deleting `SYSTEMROOT`; Winsock then failed with `WinError 10106`. Comparison is now case-insensitive.
- `tests/test_openrouter_simulator.py`: the timeout test ran without `request_limits` and with an attempt cap below the reservation (`1/10000` x 4 calls); the Pi `tool_calls` expectation `[1,1]` contradicted its scripted text-only second turn (`[1,0]`).

### Results (local, Windows, locked venv `requirements/mini-windows.lock`, Node 26.10.0)
- HEAD (`git archive`, baseline before this work): unittest 70 OK; `probes/pi/test_joint.py` 16 passed.
- Working tree before corrections: 17 simulator failures/errors; joint 16 passed.
- After migration and corrections: unittest 70 OK; joint 16 passed; `test-mcp-backports.mjs`, `test-codemode-backport.mjs`, `test_native_router.mjs` pass; `scripts.mvp` on `examples/offline-cascade.json` yields `verified=true`, spent `1/5`, two attempts (`mini-swe-agent@2.4.6`, `pi@1.9.0`), pending 0; `npm ci` from the lock succeeds with 1.9.0.
- Harness: `LOCAL_GAPS=1` (OSPS-LE-03.01 license, pre-existing, unrelated).

### Hosted CI on HEAD b6dcb55
pi18-multi-harness-offline 48658835382 (probe and windows-mvp), repository-harness 48658825833, mini-upstream-offline 48658835204, jev-offline-contract 48658834996: all success. Details and the stdio caveat are in [OPERATIONAL-CONTROLS.md](OPERATIONAL-CONTROLS.md).

### Not verified here
- Hosted GitHub Actions (`pi18-multi-harness-offline`, `verify`) not run; no push performed. Linux-only checks (`unshare --net`, `/proc` stdio test) only in CI.
- Lint/type tools flag `probes/mini/adapter.py` imports as unresolved because they use the global Python, which lacks `minisweagent`. The import lines are unchanged from HEAD and the locked venv resolves them. No checker config was added.
- No live inference, paid call, merge or fork. `npm audit` not run.

---

## Historical record: Pi 1.8.0 baseline (superseded)

User directive 2026-12-10: integrate Pi 1.8, selectively adopt compatible 1.9 changes only where they do not duplicate RMH. Native versus external routing remains undecided.

## Evidence
Pi v1.8.0 release changelog dated Dec 3, v1.9.0 Dec 9. Manifest blobs 78fda0b03a2ae3a51fdaa6b9d861989aff52f2af / cb3276fdf47093d0e46c7487040d5820cef7a7ae. Changelog blobs d1e7ddf2f0dfe11ff8136afebe06542026c8c8ad / 0e290a3459e7eed293c108bb7a30dc53e3449a23.
- packages/coding-agent/src/core/sdk.ts: identical (bd5779f93634bcc84bcc98f3711077370094bb78 / bd5779f93634bcc84bcc98f3711077370094bb78)
- packages/coding-agent/src/core/virtual-models.ts: identical (269ef6858350fd749ea8c168423f8a50a8851bbb / 269ef6858350fd749ea8c168423f8a50a8851bbb)
- packages/coding-agent/examples/extensions/jev-router.ts: identical (78130dd1c42f3897da0e1814db1c856071d097df / 78130dd1c42f3897da0e1814db1c856071d097df)
- packages/coding-agent/src/core/session-manager.ts: identical (cf03961ad61c0e41f7f2a8a4e1e996dba625edba / cf03961ad61c0e41f7f2a8a4e1e996dba625edba)
Virtual model test blob identical 3650c2ccd44e26fba03bfa0f45190fa5fcc09f61. Native virtual routing therefore predates 1.9; no need to backport it.

## Backport disposition
- ProviderModelConfig typing fix: eligible when typed provider extensions needed; runtime already supported fields in 1.8. No copy until type regression demonstrated.
- Stdio MCP orphan cleanup and malformed OAuth callback fix: eligible upstream fixes, require focused regression and patch dependency review before enabling MCP. Not used by current offline adapter.
- Codemode api lookup, shorter prompt, ranking and MCP tool name fixes: defer until tool integration requires them; measure token and compatibility impact.
- Google Ultra subscription, UI ranking/keybindings, image generation: outside current minimal scope.
- Native Jev routing policy: explicitly undecided, not copied or activated.

No source backport accepted yet; no unsupported claim that patches are applied. Use pinned unmodified 1.8.0 and upstream SDK for offline agent integration; only add proven minimal changes. No fork, paid inference or merge.

### First selective source backports
The prior Pi 1.8 joint probe passed 2 tests in 2.16s on 28cd9fd (run 48487522277), canonical 42 tests (48487522225). Adopt exactly the two small 1.9 MCP changes using guarded in-place patching of installed 1.8 dependency, not a parallel MCP implementation. Source OAuth callback e58b47650cab0ff433687365c423ac7f646432f2 -> cb0dc1ce728a697574ad2c797d715f91974c6694; stdio f26c118bb9803630e908b3bd4b423d648ce175e9 -> c1179fc4c499f33112e52fabba8cac44b3b29ca0. Tests exercise malformed callback and valid callback, and spontaneous wrapper exit with helper process. Pending CI. SDK probe keeps MCP disabled; full bundled CLI not patched. No fork. Codemode changes 41579bb, 4d1a0f0, 3b30863 span discovery library and host extensions; cannot use only a package version override to activate the shorter prompt. Defer full host change until a tested replacement of the old extension is available. No parallel tool discovery implementation.

### Codemode selective replacement
MCP fixes verified at dbc5adf: 48488621601, 48488621556, 48488621632, 48488621548 all green. Adopt published 1.9 Codemode library and matched Codemode/Tool Search host modules in place of 1.8 counterparts; patch outputSchema and inlineBudget only in 1.8 core. No independent discovery implementation or router. Probe enables upstream SDK extension and invokes api() then a real nested fixture tool with scripted model. Pending CI. MCP host extension compatibility, bundled CLI, published-package integrity lock and live token/cost effect are not established; MCP remains disabled in fixture. Mixed package versions intentional, not a supported upstream release.

Codemode CI 48489916363 failed at ESM import because the 1.9 Tool Search depends on the new MCP input-schema validator; MCP regression step passed. Import the exact upstream input-schema and index modules from the published MCP 1.9 tarball (source input-schema 9da17b3 -> edeb9ee, index 83ce1ed -> dc8274d), preserving other 1.8 MCP files and previously tested patches. Add nested invalid-name regression. Pending CI; no claim of verified full integration.

CI 48490192347 confirmed MCP fixes, schema validator and Codemode sandbox initialization; nested execution failed because SDK tools:["codemode"] is an allowlist, excluding the registered fixture tool. Correct fixture allowlist explicitly to include fixture_echo while exposing only codemode; verify callable set and nested result. No expansion of production tool permission. Pending CI.

Run 48490425888 passed MCP regressions, schema compatibility, callable registry, api() discovery and actual nested tool execution assertions. Only the final assertion inspected session.systemPrompt after the run, when the SDK intentionally returns the base prompt instead of the per-run sections. Correct the assertion to inspect the persisted system transcript section, as the upstream test does, and require zero-budget namespace listing without inlined tool description. Pending CI.
