// Offline tests for the CANDIDATE policy (candidate/jev-candidate.ts). No network, no inference.
import { jiti } from './load.mjs';
const CAND = 'C:/Users/igorb/AppData/Local/Temp/tc-audit/candidate/jev-candidate.ts';
const results = [];
const check = (name, ok, detail) => results.push({ name, pass: ok === true, detail: detail === undefined ? null : detail });
const cat = {
  'anthropic/claude-haiku-5-5': { provider: 'anthropic', id: 'claude-haiku-5-5' },
  'anthropic/claude-sonnet-5-5': { provider: 'anthropic', id: 'claude-sonnet-5-5' },
};
function reg({ classifier = 'complex', hasClassifier = true } = {}) {
  const calls = { findOfType: [], classify: 0, prompt: undefined };
  return { calls, modelRegistry: {
    find(p, id) { return cat[`${p}/${id}`]; },
    findOfType(type, p, id) { calls.findOfType.push(`${type}:${p}/${id}`); return hasClassifier && type === 'classifier' ? { type } : undefined; },
    async classify(_m, ctx) {
      calls.classify++; calls.prompt = ctx.state.prompt;
      if (classifier === 'error') return { stopReason: 'error' };
      const p = classifier === 'complex' ? 0.9 : 0.1;
      return { stopReason: 'stop', answers: { complexity: { type: 'choice', probabilities: { complex: p } } } };
    },
  } };
}
const user = (t) => ({ role: 'user', content: t });
const asst = () => ({ role: 'assistant', content: [{ type: 'text', text: 'x' }] });
const tool = (ok) => ({ role: 'toolResult', toolName: 'bash', isError: !ok, content: [{ type: 'text', text: 'r' }] });
async function load() {
  let v; const pi = { on() {}, registerVirtualModel(x) { v = x; }, registerCommand() {}, registerTool() {}, registerProvider() {}, getSettings: () => ({}), appendEntry() {}, sendMessage() {}, sendUserMessage() {} };
  (await jiti.import(CAND)).default(pi); return v;
}
const ref = (r) => `${r.model?.provider}/${r.model?.id}`;

{ // C1 simple task -> cheap, classifier via OpenRouter key-backed provider
  const v = await load(); const { modelRegistry, calls } = reg({ classifier: 'standard' });
  const r = await v.route({ reason: 'user', messages: [user('corrija typo')], thinkingLevel: 'low' }, { modelRegistry });
  check('C1 simple -> Haiku (cheap start)', ref(r) === 'anthropic/claude-haiku-5-5' && r.state.phase === 'cheap', ref(r));
  check('C1 classifier resolved via openrouter/~typesafe/jev-latest', calls.findOfType[0] === 'classifier:openrouter/~typesafe/jev-latest', calls.findOfType[0]);
  check('C1 classifier input = last user text', calls.prompt === 'corrija typo', calls.prompt);
}
{ // C2 complex -> escalated (persisted)
  const v = await load(); const { modelRegistry } = reg({ classifier: 'complex' });
  const r = await v.route({ reason: 'user', messages: [user('refatore auth')], thinkingLevel: 'medium' }, { modelRegistry });
  check('C2 complex -> Sonnet, phase escalated', ref(r) === 'anthropic/claude-sonnet-5-5' && r.state.phase === 'escalated', ref(r));
}
{ // C3 classifier error -> cheap (not planner)
  const v = await load(); const { modelRegistry } = reg({ classifier: 'error' });
  const r = await v.route({ reason: 'user', messages: [user('x')], thinkingLevel: 'medium' }, { modelRegistry });
  check('C3 classifier error -> Haiku', ref(r) === 'anthropic/claude-haiku-5-5', ref(r));
}
{ // C4 classifier absent -> cheap, no classify call
  const v = await load(); const { modelRegistry, calls } = reg({ hasClassifier: false });
  const r = await v.route({ reason: 'user', messages: [user('x')], thinkingLevel: 'medium' }, { modelRegistry });
  check('C4 classifier absent -> Haiku, classify not called', ref(r) === 'anthropic/claude-haiku-5-5' && calls.classify === 0, `${ref(r)} classify=${calls.classify}`);
}
{ // C5 two failed tools this turn on cheap -> escalate, persisted
  const v = await load(); const { modelRegistry } = reg({ classifier: 'standard' });
  const st = { phase: 'cheap', model: 'anthropic/claude-haiku-5-5' };
  const msgs = [user('edite'), asst(), tool(false), asst(), tool(false), asst()];
  const r = await v.route({ reason: 'continuation', messages: msgs, state: st, thinkingLevel: 'medium' }, { modelRegistry });
  check('C5 two failed tools -> escalate to Sonnet', ref(r) === 'anthropic/claude-sonnet-5-5' && r.state.phase === 'escalated', ref(r));
}
{ // C6 one failed tool -> stays cheap
  const v = await load(); const { modelRegistry } = reg({ classifier: 'standard' });
  const st = { phase: 'cheap', model: 'anthropic/claude-haiku-5-5' };
  const r = await v.route({ reason: 'continuation', messages: [user('e'), asst(), tool(false), asst()], state: st, thinkingLevel: 'medium' }, { modelRegistry });
  check('C6 one failed tool -> stays Haiku', ref(r) === 'anthropic/claude-haiku-5-5', ref(r));
}
{ // C7 escalation is one-way: escalated state never returns to cheap, even with no errors
  const v = await load(); const { modelRegistry } = reg({ classifier: 'standard' });
  const st = { phase: 'escalated', model: 'anthropic/claude-sonnet-5-5' };
  const r = await v.route({ reason: 'user', messages: [user('nova tarefa simples')], state: st, thinkingLevel: 'medium' }, { modelRegistry });
  check('C7 escalated state persists (no de-escalation)', ref(r) === 'anthropic/claude-sonnet-5-5', ref(r));
}
{ // C8 operational failure (model error) must NOT escalate capability
  const v = await load(); const { modelRegistry } = reg({ classifier: 'standard' });
  const st = { phase: 'cheap', model: 'anthropic/claude-haiku-5-5' };
  const r = await v.route({ reason: 'retry', failed: { model: { provider: 'anthropic', id: 'claude-haiku-5-5' } }, messages: [user('x'), asst()], state: st, thinkingLevel: 'medium' }, { modelRegistry });
  check('C8 operational failure does not escalate capability', ref(r) === 'anthropic/claude-haiku-5-5', ref(r));
}
{ // C9 direct (summaries/compaction) -> cheap, no classification
  const v = await load(); const { modelRegistry, calls } = reg({ classifier: 'complex' });
  const r = await v.route({ reason: 'direct', messages: [user('resuma')], thinkingLevel: 'low' }, { modelRegistry });
  check('C9 direct -> Haiku, no classification', ref(r) === 'anthropic/claude-haiku-5-5' && calls.classify === 0, ref(r));
}
{ // C10 missing target model: throws (no silent fallback), same as current jev
  const v = await load();
  const modelRegistry = { find() { return undefined; }, findOfType() { return undefined; }, async classify() { return { stopReason: 'error' }; } };
  let err = null; try { await v.route({ reason: 'direct', messages: [user('x')], thinkingLevel: 'low' }, { modelRegistry }); } catch (e) { err = String(e.message); }
  check('C10 unregistered target throws exact error', err === 'Model anthropic/claude-haiku-5-5 is not in the catalog', err);
}
const passed = results.filter((r) => r.pass).length;
console.log(JSON.stringify({ total: results.length, passed, failed: results.filter((r) => !r.pass), results }, null, 1));
