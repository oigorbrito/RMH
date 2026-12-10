// Integrated offline E2E: jev/auto (v3, composed to router/<id>) -> pi-router real functions -> channel.
// Transport and classifier are mocks. No network, no inference.
import { jiti } from './load.mjs';
import { readFileSync } from 'node:fs';
const results = [];
const check = (name, ok, detail) => results.push({ name, pass: ok === true, detail: detail === undefined ? null : detail });
const cfg = JSON.parse(readFileSync('C:/Users/igorb/AppData/Local/Temp/tc-audit/config-candidate/pi-router.candidate.json', 'utf8'));
const router = await jiti.import('C:/Users/igorb/.pi/agent/npm/node_modules/pi-router/index.ts');
const all = [
  { provider: 'anthropic', id: 'claude-haiku-5-5', api: 'anthropic-messages', contextWindow: 1000000, maxTokens: 128000, input: ['text', 'image'], reasoning: true, cost: { input: 0.1, output: 0.5, cacheRead: 0.01, cacheWrite: 0.125 } },
  { provider: 'anthropic', id: 'claude-sonnet-5-5', api: 'anthropic-messages', contextWindow: 1000000, maxTokens: 128000, input: ['text', 'image'], reasoning: true, cost: { input: 2, output: 10, cacheRead: 0.1, cacheWrite: 2.5 } },
  { provider: 'openai-codex', id: 'gpt-6.1-terra', api: 'openai-responses', contextWindow: 500000, maxTokens: 128000, input: ['text', 'image'], reasoning: true, cost: { input: 1, output: 5, cacheRead: 0.05, cacheWrite: 1.25 } },
  { provider: 'jev-cand', id: 'auto', api: 'pi-virtual', contextWindow: 1000000, maxTokens: 128000, input: ['text'], reasoning: true, cost: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0 } },
];
const modelMap = router.buildModelMap(all);
const mirrors = router.createMirrorModels(cfg.models, modelMap, []);
const find = (p, id) => (p === 'router' ? mirrors.find((m) => m.id === id) : all.find((m) => m.provider === p && m.id === id));
const V3 = 'C:/Users/igorb/AppData/Local/Temp/tc-audit/candidate/jev-candidate-v3-composed.ts';
let v; const pi = { on() {}, registerVirtualModel(x) { v = x; }, registerCommand() {}, registerTool() {}, registerProvider() {}, getSettings: () => ({}), appendEntry() {}, sendMessage() {}, sendUserMessage() {} };
(await jiti.import(V3)).default(pi);
const user = (t) => ({ role: 'user', content: t });
const asst = () => ({ role: 'assistant', content: [{ type: 'text', text: 'x' }] });
const tool = (name, text) => ({ role: 'toolResult', toolName: name, isError: true, content: [{ type: 'text', text }] });
function ctxWith({ probs = { simple: 0.9, moderate: 0.05, hard: 0.05 }, mode = 'ok', present = true } = {}) {
  const notes = [];
  return { notes, ctx: { modelRegistry: {
    find, findOfType: (t, p, id) => (present && t === 'classifier' && p === 'openrouter' && id === '~typesafe/jev-latest' ? { t } : undefined),
    classify: async () => (mode === 'error' ? { stopReason: 'error' } : { stopReason: 'stop', answers: { difficulty: { type: 'choice', probabilities: probs } } }),
  }, ui: { notify: (m, l) => notes.push({ m, l }) } } };
}
const channelOf = (routeModel) => {
  const order = router.__testRunWithRouterState(router.__testCreateRouterState(), () => router.determineChannelOrder(routeModel.id, cfg.models.find((m) => m.id === routeModel.id), cfg, true));
  return order;
};
async function run(req, c) { return v.route({ thinkingLevel: 'medium', ...req }, c.ctx); }

// S1: simple new task -> router haiku -> anthropic channel (mock transport)
{ const c = ctxWith(); const r = await run({ reason: 'user', messages: [user('fix typo')], state: undefined }, c);
  const ok = r.model.id === 'claude-haiku-5-5' && r.model.api === 'pi-router';
  check('E1 simple task routes to router haiku (physical, api pi-router)', ok, `${r.model.id}/${r.model.api}`);
  const ch = channelOf(r.model); check('E1b haiku channel is anthropic', Array.isArray(ch) && ch[0].startsWith('anthropic'), JSON.stringify(ch)); }
// S2: hard task -> router sonnet
{ const c = ctxWith({ probs: { simple: 0.05, moderate: 0.05, hard: 0.9 } }); const r = await run({ reason: 'user', messages: [user('redesign concurrency')], state: undefined }, c);
  check('E2 hard task routes to router/claude-sonnet-5-5', r.model.id === 'claude-sonnet-5-5', `${r.model.provider}/${r.model.id}`); }
// S3: classifier error -> cheap baseline, warning, persisted failure
{ const c = ctxWith({ mode: 'error' }); const r = await run({ reason: 'user', messages: [user('a')], state: undefined }, c);
  check('E3 classifier error -> cheap baseline + persisted classifierFailure=error', r.model.id === 'claude-haiku-5-5' && r.state.classifierFailure === 'error', r.state.classifierFailure);
  check('E3b warning text is jev/auto', c.notes.some((n) => n.m.includes('jev/auto') && n.l === 'warning'), c.notes.map((n) => n.m).join('|')); }
// S4: cheap start + 3 cognitive failures -> router terra (cheap->mid); reason persisted; terra channel openai-codex
{ const c = ctxWith({ probs: { simple: 0.9, moderate: 0.05, hard: 0.05 } });
  const st0 = (await run({ reason: 'user', messages: [user('bug')], state: undefined }, c)).state;
  const f = () => tool('edit', 'Could not find the exact text');
  const msgs = [user('bug'), asst(), f(), f(), f()];
  const r = await run({ reason: 'user', messages: msgs, state: st0 }, c);
  check('E4 cheap start + 3 cognitive failures escalate to router/gpt-6.1-terra', r.model.id === 'gpt-6.1-terra' && r.state.escalated === true, `${r.model.id}`);
  check('E4b escalation reason persisted in state', typeof r.state.escalationReason === 'string' && r.state.escalationReason.includes('3 falhas'), r.state.escalationReason);
  const ch = channelOf(r.model); check('E4c terra channel is openai-codex', Array.isArray(ch) && ch[0].startsWith('openai-codex'), JSON.stringify(ch));
  // S4d: mid start + 2 cognitive failures -> router sonnet (mid->strong), once per task
  const c2 = ctxWith({ probs: { simple: 0.1, moderate: 0.8, hard: 0.1 } });
  const st1 = (await run({ reason: 'user', messages: [user('bug')], state: undefined }, c2)).state;
  const r2 = await run({ reason: 'user', messages: [user('bug'), asst(), f(), f()], state: st1 }, c2);
  check('E4d mid start + 2 cognitive failures escalate to router/claude-sonnet-5-5 once', r2.model.id === 'claude-sonnet-5-5' && r2.state.escalated === true, r2.model.id);
  const r3 = await run({ reason: 'user', messages: [user('bug'), asst(), f(), f(), f(), f()], state: r2.state }, c2);
  check('E4e no second escalation within the same task (sonnet is top level)', r3.model.id === 'claude-sonnet-5-5', r3.model.id); }
// S5: operational failures (timeouts) do not escalate (negative control)
{ const c = ctxWith({ probs: { simple: 0.1, moderate: 0.8, hard: 0.1 } });
  const st0 = (await run({ reason: 'user', messages: [user('bug')], state: undefined }, c)).state;
  const msgs = [user('bug'), asst(), tool('bash', 'ETIMEDOUT'), tool('bash', 'ETIMEDOUT'), tool('bash', 'rate limit exceeded')];
  const r = await run({ reason: 'user', messages: msgs, state: st0 }, c);
  check('E5 operational failures do not escalate from mid (negative control)', r.model.id === 'gpt-6.1-terra' && r.state.escalated === false, r.model.id); }
// S6: operational retry keeps capability level (recovery path)
{ const c = ctxWith({ probs: { simple: 0.1, moderate: 0.1, hard: 0.8 } });
  const st0 = (await run({ reason: 'user', messages: [user('x')], state: undefined }, c)).state;
  const r = await run({ reason: 'retry', failed: { model: find('router', 'claude-sonnet-5-5') }, messages: [user('x'), asst()], state: st0 }, c);
  check('E6 retry after transport failure keeps level (sonnet)', r.model.id === 'claude-sonnet-5-5', r.model.id); }
// S7: new task re-classifies; compaction/direct requests use baseline without state
{ const c = ctxWith({ probs: { simple: 0.1, moderate: 0.1, hard: 0.8 } });
  const r = await run({ reason: 'direct', messages: [user('summarize')], state: undefined }, c);
  check('E7 direct request uses cheap baseline and returns no state', r.model.id === 'claude-haiku-5-5' && r.state === undefined, r.state); }
// S8: legacy v1 state (phase/model) migrates without error
{ const c = ctxWith(); const r = await run({ reason: 'user', messages: [user('a'), asst(), user('b')], state: { phase: 'implementation', model: 'anthropic/claude-haiku-5-5' } }, c);
  check('E8 legacy v1 session state migrates to new task', r.state?.taskId === 2 && !!r.model, JSON.stringify(r.state)); }
// N1 negative control: unregistered target fails loudly (no silent fallback)
{ const c = ctxWith(); c.ctx.modelRegistry.find = () => undefined;
  let err = null; try { await run({ reason: 'user', messages: [user('a')], state: undefined }, c); } catch (e) { err = String(e.message); }
  check('N1 missing router model throws instead of silent fallback', err !== null && err.includes('not in the catalog'), err); }
// N2 negative control: no virtual model reached through the composition
{ const c = ctxWith(); const r = await run({ reason: 'user', messages: [user('a')], state: undefined }, c);
  check('N2 composed route never reaches pi-virtual api', r.model.api !== 'pi-virtual', r.model.api); }
const passed = results.filter((r) => r.pass).length;
console.log(JSON.stringify({ total: results.length, passed, failed: results.filter((r) => !r.pass), results }, null, 1));
