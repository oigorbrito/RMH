# Pi baseline and selective backport decision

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
