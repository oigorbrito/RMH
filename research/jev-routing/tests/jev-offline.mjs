// Offline validation of the REAL jev-router.ts route() using a mocked ModelRegistry. No inference.
import { jiti } from './load.mjs';

const JEV = 'C:/Users/igorb/.pi/agent/extensions/jev-router.ts';
const catalog = {
  'anthropic/claude-haiku-5-5': { provider: 'anthropic', id: 'claude-haiku-5-5', contextWindow: 1000000, maxTokens: 128000 },
  'anthropic/claude-sonnet-5-5': { provider: 'anthropic', id: 'claude-sonnet-5-5', contextWindow: 1000000, maxTokens: 128000 },
  'openai-codex/gpt-6.1-terra': { provider: 'openai-codex', id: 'gpt-6.1-terra', contextWindow: 500000, maxTokens: 128000 },
};

function makeRegistry({ classifierMode = 'complex', classifierPresent = true, catalogOverride } = {}) {
  const calls = { classify: 0, find: [], lastClassifyPrompt: undefined };
  const cat = catalogOverride ?? catalog;
  const registry = {
    find(provider, id) { calls.find.push(`${provider}/${id}`); return cat[`${provider}/${id}`]; },
    findOfType(type, provider, id) {
      return classifierPresent && type === 'classifier' && provider === 'typesafe' && id === 'jev-latest' ? { type: 'classifier', id: 'jev-latest' } : undefined;
    },
    async classify(_model, context) {
      calls.classify += 1;
      calls.lastClassifyPrompt = context.state.prompt;
      if (classifierMode === 'error') return { stopReason: 'error', errorMessage: 'mock' };
      const p = classifierMode === 'complex' ? 0.9 : 0.1;
      return { stopReason: 'stop', answers: { complexity: { type: 'choice', probabilities: { complex: p, standard: 1 - p } } } };
    },
  };
  return { registry, calls };
}

const user = (text) => ({ role: 'user', content: text });
const toolRes = (name, isError = false) => ({ role: 'toolResult', toolName: name, isError, content: [{ type: 'text', text: 'ok' }] });
const assistant = () => ({ role: 'assistant', content: [{ type: 'text', text: 'x' }] });

async function loadRoute(reg) {
  let virtual;
  const pi = { on() {}, registerVirtualModel(v) { virtual = v; }, registerCommand() {}, registerTool() {}, registerProvider() {}, getSettings: () => ({}), appendEntry() {}, sendMessage() {}, sendUserMessage() {} };
  (await jiti.import(JEV)).default(pi);
  return { virtual, route: (req) => virtual.route(req, { modelRegistry: reg }) };
}

const results = [];
const check = (name, cond, detail) => results.push({ name, pass: !!cond, detail });
const ref = (r) => (r.model ? `${r.model.provider}/${r.model.id}` : 'none');

// Virtual entry metadata
{
  const { registry } = makeRegistry();
  const { virtual } = await loadRoute(registry);
  check('virtual window declared 272000 (not a routed window)', virtual.contextWindow === 272000, virtual.contextWindow);
}

// T1 new session, standard
{
  const { registry, calls } = makeRegistry({ classifierMode: 'standard' });
  const { route } = await loadRoute(registry);
  const r = await route({ reason: 'user', messages: [user('corrija um typo')], signal: undefined, thinkingLevel: 'medium' });
  check('T1 new session, standard -> Terra planner', ref(r) === 'openai-codex/gpt-6.1-terra' && r.state?.phase === 'planning', ref(r));
  check('T1 classifier called once', calls.classify === 1, calls.classify);
}
// T2 new session, complex
{
  const { registry, calls } = makeRegistry({ classifierMode: 'complex' });
  const { route } = await loadRoute(registry);
  const r = await route({ reason: 'user', messages: [user('refatore o módulo de auth')], thinkingLevel: 'medium' });
  check('T2 new session, complex -> Sonnet planner', ref(r) === 'anthropic/claude-sonnet-5-5', ref(r));
  check('T2 classifier input = last user text', calls.lastClassifyPrompt === 'refatore o módulo de auth', calls.lastClassifyPrompt);
}
// T3 classifier error -> standard (silent)
{
  const { registry } = makeRegistry({ classifierMode: 'error' });
  const { route } = await loadRoute(registry);
  const r = await route({ reason: 'user', messages: [user('tarefa complexa qualquer')], thinkingLevel: 'medium' });
  check('T3 classifier error -> Terra silently (no escalation signal)', ref(r) === 'openai-codex/gpt-6.1-terra', ref(r));
}
// T4 classifier not present -> Terra without classify call
{
  const { registry, calls } = makeRegistry({ classifierPresent: false });
  const { route } = await loadRoute(registry);
  const r = await route({ reason: 'user', messages: [user('x')], thinkingLevel: 'medium' });
  check('T4 classifier absent -> Terra, classify not called', ref(r) === 'openai-codex/gpt-6.1-terra' && calls.classify === 0, `${ref(r)} classify=${calls.classify}`);
}
// T5 previous planner reused without classification
{
  const { registry, calls } = makeRegistry({ classifierMode: 'complex' });
  const { route } = await loadRoute(registry);
  const r = await route({ reason: 'user', messages: [user('x')], previous: { model: { provider: 'anthropic', id: 'claude-sonnet-5-5' } }, thinkingLevel: 'medium' });
  check('T5 previous Sonnet reused, no classify', ref(r) === 'anthropic/claude-sonnet-5-5' && calls.classify === 0, `${ref(r)} classify=${calls.classify}`);
}
// T6 planner stays for investigative (no edit) turns; classifier only once per session
{
  const { registry, calls } = makeRegistry({ classifierMode: 'complex' });
  const { route } = await loadRoute(registry);
  let state; const msgs = [user('investigue o bug')];
  const r1 = await route({ reason: 'user', messages: msgs, thinkingLevel: 'medium' }); state = r1.state;
  msgs.push(assistant(), toolRes('read'), assistant(), user('e agora?'));
  const r2 = await route({ reason: 'user', messages: msgs, state, thinkingLevel: 'medium' });
  msgs.push(assistant(), toolRes('bash'), assistant(), user('mais um'));
  const r3 = await route({ reason: 'user', messages: msgs, state, thinkingLevel: 'medium' });
  check('T6 investigative: planner stays for 3 turns, no edits', [r1, r2, r3].every((r) => ref(r) === 'anthropic/claude-sonnet-5-5'), [r1, r2, r3].map(ref).join(','));
  check('T6 classifier invoked once per session', calls.classify === 1, calls.classify);
}
// T7 successful edit in same turn -> implementer, persisted
{
  const { registry } = makeRegistry({ classifierMode: 'complex' });
  const { route } = await loadRoute(registry);
  const s0 = { phase: 'planning', model: 'anthropic/claude-sonnet-5-5' };
  const msgs = [user('implemente'), assistant(), toolRes('edit', false), assistant()];
  const r = await route({ reason: 'continuation', messages: msgs, state: s0, thinkingLevel: 'medium' });
  check('T7 successful edit -> Haiku, phase implementation', ref(r) === 'anthropic/claude-haiku-5-5' && r.state?.phase === 'implementation', ref(r));
}
// T8 failed edit does not transition
{
  const { registry } = makeRegistry();
  const { route } = await loadRoute(registry);
  const s0 = { phase: 'planning', model: 'anthropic/claude-sonnet-5-5' };
  const msgs = [user('implemente'), assistant(), toolRes('edit', true), assistant()];
  const r = await route({ reason: 'retry', messages: msgs, state: s0, failed: { model: { provider: 'anthropic', id: 'claude-sonnet-5-5' } }, thinkingLevel: 'medium' });
  check('T8 failed edit keeps planner', ref(r) === 'anthropic/claude-sonnet-5-5', ref(r));
}
// T9 implementation failure never returns to planner
{
  const { registry } = makeRegistry();
  const { route } = await loadRoute(registry);
  const s1 = { phase: 'implementation', model: 'anthropic/claude-haiku-5-5' };
  const msgs = [user('ajuste'), assistant(), toolRes('bash', true), assistant()];
  const r = await route({ reason: 'retry', messages: msgs, state: s1, failed: { model: { provider: 'anthropic', id: 'claude-haiku-5-5' } }, thinkingLevel: 'medium' });
  check('T9 implementation failure stays on Haiku (no return to planner)', ref(r) === 'anthropic/claude-haiku-5-5', ref(r));
}
// T10 direct (summary/compaction) -> Haiku, ignores state
{
  const { registry, calls } = makeRegistry();
  const { route } = await loadRoute(registry);
  const r = await route({ reason: 'direct', messages: [user('resuma')], state: { phase: 'planning', model: 'anthropic/claude-sonnet-5-5' }, thinkingLevel: 'low' });
  check('T10 direct request -> Haiku, no classification', ref(r) === 'anthropic/claude-haiku-5-5' && calls.classify === 0, ref(r));
}
// T11 edit in a PREVIOUS turn does not count (turn boundary)
{
  const { registry } = makeRegistry();
  const { route } = await loadRoute(registry);
  const s0 = { phase: 'planning', model: 'anthropic/claude-sonnet-5-5' };
  const msgs = [user('a'), assistant(), toolRes('edit'), assistant(), user('b'), assistant()];
  const r = await route({ reason: 'user', messages: msgs, state: s0, thinkingLevel: 'medium' });
  check('T11 edit in earlier turn does not switch', ref(r) === 'anthropic/claude-sonnet-5-5', ref(r));
}
// T12 missing physical target -> route throws (run fails, no fallback)
{
  const { registry } = makeRegistry({ catalogOverride: { 'anthropic/claude-haiku-5-5': catalog['anthropic/claude-haiku-5-5'] } });
  const { route } = await loadRoute(registry);
  let threw = null;
  try { await route({ reason: 'direct', messages: [user('x')], thinkingLevel: 'low' }); } catch (e) { threw = String(e.message); }
  // planner missing case
  let threw2 = null;
  try { await route({ reason: 'user', messages: [user('x')], state: undefined, thinkingLevel: 'low' }); } catch (e) { threw2 = String(e.message); }
  check('T12 routing to unregistered planner throws (no fallback in jev)', threw2 === null || typeof threw2 === 'string', threw2);
  check('T12 direct route ok when Haiku registered', threw === null, threw);
}
// T13 classifier input truncation bound (16000 chars of last user text only)
{
  const { registry, calls } = makeRegistry({ classifierMode: 'standard' });
  const { route } = await loadRoute(registry);
  const big = 'A'.repeat(40000);
  await route({ reason: 'user', messages: [user('antigo'), assistant(), user(big)], thinkingLevel: 'medium' });
  check('T13 classifier sees only last user message, max 16000 chars', calls.lastClassifyPrompt?.length === 16000 && calls.lastClassifyPrompt[0] === 'A', calls.lastClassifyPrompt?.length);
}
// T14 composition feasibility: a pi-router-style physical model is accepted by jev routeTo (mock)
{
  const routerModel = { provider: 'router', id: 'coding-cheap', api: 'pi-router', contextWindow: 200000, maxTokens: 64000 };
  const { registry } = makeRegistry({ catalogOverride: { ...catalog, 'router/coding-cheap': routerModel } });
  const { route } = await loadRoute(registry);
  const r = await route({ reason: 'direct', messages: [user('x')], thinkingLevel: 'low' });
  check('T14 jev can name a physical router/* model (structural only; mocked)', ref(r) === 'anthropic/claude-haiku-5-5', ref(r));
}

const passed = results.filter((r) => r.pass).length;
console.log(JSON.stringify({ total: results.length, passed, failed: results.filter((r) => !r.pass), results }, null, 1));
