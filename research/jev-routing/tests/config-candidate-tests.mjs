// Offline validation of the pi-router CANDIDATE config with real pi-router functions. No network.
import { jiti } from './load.mjs';
import { readFileSync, writeFileSync, copyFileSync } from 'node:fs';
const ROUTER = 'C:/Users/igorb/.pi/agent/npm/node_modules/pi-router/index.ts';
const results = [];
const check = (name, ok, detail) => results.push({ name, pass: ok === true, detail: detail === undefined ? null : detail });
const cfg = JSON.parse(readFileSync('C:/Users/igorb/AppData/Local/Temp/tc-audit/config-candidate/pi-router.candidate.json', 'utf8'));
const router = await jiti.import(ROUTER);

const all = [
  { provider: 'anthropic', id: 'claude-haiku-5-5', api: 'anthropic-messages', contextWindow: 1000000, maxTokens: 128000, input: ['text', 'image'], reasoning: true, cost: { input: 0.1, output: 0.5, cacheRead: 0.01, cacheWrite: 0.125 } },
  { provider: 'anthropic', id: 'claude-sonnet-5-5', api: 'anthropic-messages', contextWindow: 1000000, maxTokens: 128000, input: ['text', 'image'], reasoning: true, cost: { input: 2, output: 10, cacheRead: 0.1, cacheWrite: 2.5 } },
  { provider: 'openai-codex', id: 'gpt-6.1-terra', api: 'openai-responses', contextWindow: 500000, maxTokens: 128000, input: ['text', 'image'], reasoning: true, cost: { input: 1, output: 5, cacheRead: 0.05, cacheWrite: 1.25 } },
  { provider: 'jev-cand', id: 'auto', api: 'pi-virtual', contextWindow: 1000000, maxTokens: 128000, input: ['text'], reasoning: true, cost: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0 } },
];
const modelMap = router.buildModelMap(all);
const mirrors = router.createMirrorModels(cfg.models, modelMap, []);
const ids = mirrors.map((m) => m.id);
check('P1 three router levels created', ['claude-haiku-5-5', 'gpt-6.1-terra', 'claude-sonnet-5-5'].every((i) => ids.includes(i)), ids.join(','));
check('P2 mirror models are physical router models (api pi-router)', mirrors.every((m) => m.api === 'pi-router' && m.api !== 'pi-virtual'), mirrors.map((m) => m.api).join(','));
check('P3 no virtual model is used as a channel', cfg.models.every((m) => m.channels.every((c) => !/jev/i.test(c))), JSON.stringify(cfg.models.map((m) => m.channels)));

let st;
const session = router.__testCreateRouterState ? router.__testCreateRouterState() : undefined;
for (const m of cfg.models) {
  let order;
  try { order = router.__testRunWithRouterState(session, () => router.determineChannelOrder(m.id, m, cfg, true)); }
  catch (e) { order = `error:${String(e.message).slice(0, 120)}`; }
  check(`P4 ${m.id} channel order follows configuration (manual, no price)`, Array.isArray(order) && order[0].startsWith(m.channels[0]), JSON.stringify(order));
}

// Composition (candidate only, copy in temp): jev levels point at router/<id>. Original jev is NOT changed.
{
  const src = readFileSync('C:/Users/igorb/AppData/Local/Temp/tc-audit/candidate/jev-candidate-v2-applyready.ts', 'utf8');
  const patched = src
    .replace('cheap: "anthropic/claude-haiku-5-5"', 'cheap: "router/claude-haiku-5-5"')
    .replace('mid: "openai-codex/gpt-6.1-terra"', 'mid: "router/gpt-6.1-terra"')
    .replace('strong: "anthropic/claude-sonnet-5-5"', 'strong: "router/claude-sonnet-5-5"');
  if (patched === src) throw new Error('composition patch did not apply');
  writeFileSync('C:/Users/igorb/AppData/Local/Temp/tc-audit/candidate/jev-candidate-composed.ts', patched);
  const { jiti: j2 } = await import('./load.mjs');
  let reg; const pi = { on() {}, registerVirtualModel(x) { reg = x; }, registerCommand() {}, registerTool() {}, registerProvider() {}, getSettings: () => ({}), appendEntry() {}, sendMessage() {}, sendUserMessage() {} };
  (await j2.import('C:/Users/igorb/AppData/Local/Temp/tc-audit/candidate/jev-candidate-composed.ts')).default(pi);
  const reg2 = { find(p, id) { return mirrors.find((m) => m.id === id && p === 'router') ? { ...mirrors.find((m) => m.id === id), provider: 'router' } : undefined; }, findOfType() { return undefined; }, async classify() { return { stopReason: 'error' }; } };
  const r = await reg.route({ thinkingLevel: 'medium', reason: 'user', messages: [{ role: 'user', content: 'x' }] }, { modelRegistry: reg2, ui: { notify() {} } });
  check('C1 composed: jev level resolves to physical router/<id> model', r.model?.provider === 'router' && r.model?.api === 'pi-router', `${r.model?.provider}/${r.model?.id}:${r.model?.api}`);
  check('C2 composed: no virtual model reached (api != pi-virtual)', r.model?.api !== 'pi-virtual', r.model?.api);
}

const passed = results.filter((r) => r.pass).length;
console.log(JSON.stringify({ total: results.length, passed, failed: results.filter((r) => !r.pass), results }, null, 1));
