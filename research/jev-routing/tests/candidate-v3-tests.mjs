// Offline tests for candidate v2. Mocks only; no network, no inference.
import { jiti } from './load.mjs';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';

const V2 = 'C:/Users/igorb/AppData/Local/Temp/tc-audit/candidate/jev-candidate-v3.ts';
const results = [];
const check = (name, ok, detail) => results.push({ name, pass: ok === true, detail: detail === undefined ? null : detail });

const models = {
  'anthropic/claude-haiku-5-5': { provider: 'anthropic', id: 'claude-haiku-5-5' },
  'openai-codex/gpt-6.1-terra': { provider: 'openai-codex', id: 'gpt-6.1-terra' },
  'anthropic/claude-sonnet-5-5': { provider: 'anthropic', id: 'claude-sonnet-5-5' },
};

function env({ probs = { simple: 0.9, moderate: 0.05, hard: 0.05 }, mode = 'ok', present = true } = {}) {
  const calls = { classify: 0, notify: [] };
  const modelRegistry = {
    find(p, id) { return models[`${p}/${id}`]; },
    findOfType(type, p, id) { return present && type === 'classifier' && p === 'openrouter' && id === '~typesafe/jev-latest' ? { type } : undefined; },
    async classify() {
      calls.classify++;
      if (mode === 'error') return { stopReason: 'error' };
      return { stopReason: 'stop', answers: { difficulty: { type: 'choice', probabilities: probs } } };
    },
  };
  const ui = { notify: (m, l) => calls.notify.push({ m, l }) };
  return { calls, ctx: { modelRegistry, ui } };
}
const user = (t) => ({ role: 'user', content: t });
const asst = () => ({ role: 'assistant', content: [{ type: 'text', text: 'x' }] });
const tool = (name, ok) => ({ role: 'toolResult', toolName: name, isError: !ok, content: [{ type: 'text', text: 'r' }] });
const ref = (r) => `${r.model?.provider}/${r.model?.id}`;

let v;
{
  let reg; const pi = { on() {}, registerVirtualModel(x) { reg = x; }, registerCommand() {}, registerTool() {}, registerProvider() {}, getSettings: () => ({}), appendEntry() {}, sendMessage() {}, sendUserMessage() {} };
  (await jiti.import(V2)).default(pi);
  v = reg;
}
const route = (req, e) => v.route({ thinkingLevel: 'medium', ...req }, e.ctx);

// V1-V3: initial three-level selection by classifier difficulty
{ const e = env({ probs: { simple: 0.9, moderate: 0.05, hard: 0.05 } }); const r = await route({ reason: 'user', messages: [user('typo')] }, e);
  check('V1 simple -> Haiku (cheap)', ref(r) === 'anthropic/claude-haiku-5-5' && r.state.difficulty === 'cheap', ref(r)); }
{ const e = env({ probs: { simple: 0.1, moderate: 0.8, hard: 0.1 } }); const r = await route({ reason: 'user', messages: [user('debug')] }, e);
  check('V2 moderate -> Terra (mid)', ref(r) === 'openai-codex/gpt-6.1-terra' && r.state.level === 'mid', ref(r)); }
{ const e = env({ probs: { simple: 0.05, moderate: 0.15, hard: 0.8 } }); const r = await route({ reason: 'user', messages: [user('redesign')] }, e);
  check('V3 hard -> Sonnet (strong)', ref(r) === 'anthropic/claude-sonnet-5-5' && r.state.level === 'strong', ref(r)); }
{ const e = env({ probs: { simple: 0.34, moderate: 0.33, hard: 0.33 } }); const r = await route({ reason: 'user', messages: [user('ambig')] }, e);
  check('V3b tie keeps lower level (cheap)', r.state.level === 'cheap', r.state.level); }

// V4-V5: classifier failure -> explicit baseline + one-time warning
{ const e = env({ mode: 'error' }); const r1 = await route({ reason: 'user', messages: [user('x')] }, e);
  const r2 = await route({ reason: 'user', messages: [user('x'), asst(), user('y')], state: r1.state }, e);
  check('V4 classifier error -> cheap baseline, warning emitted', ref(r1) === 'anthropic/claude-haiku-5-5' && e.calls.notify.length === 1 && e.calls.notify[0].l === 'warning', `${ref(r1)} notify=${e.calls.notify.length}`);
  check('V4b warning not repeated on next task', e.calls.notify.length === 1 && ref(r2) === 'anthropic/claude-haiku-5-5', `notify=${e.calls.notify.length}`); }
{ const e = env({ present: false }); const r = await route({ reason: 'user', messages: [user('x')] }, e);
  check('V5 classifier absent -> cheap, classify not called, warning', ref(r) === 'anthropic/claude-haiku-5-5' && e.calls.classify === 0 && e.calls.notify.length === 1, `classify=${e.calls.classify} notify=${e.calls.notify.length}`); }

// V6: operational failure never changes capability level
{ const e = env(); const st = { level: 'strong', difficulty: 'strong', taskId: 1, escalated: false, warned: false };
  const r = await route({ reason: 'retry', failed: { model: models['anthropic/claude-sonnet-5-5'], message: { stopReason: 'error' } }, messages: [user('x'), asst()], state: st }, e);
  check('V6 operational failure keeps Sonnet, no classifier call', ref(r) === 'anthropic/claude-sonnet-5-5' && e.calls.classify === 0, ref(r)); }
{ const e = env(); const st = { level: 'cheap', difficulty: 'cheap', taskId: 1, escalated: false, warned: false };
  const msgs = [user('x'), asst(), tool('bash', false), asst(), tool('bash', false), asst(), tool('bash', false)];
  const r = await route({ reason: 'retry', failed: { model: models['anthropic/claude-haiku-5-5'], message: { stopReason: 'error' } }, messages: msgs, state: st }, e);
  check('V6b operational retry with 3 tool errors still does not escalate on retry path', ref(r) === 'anthropic/claude-haiku-5-5' && r.state.escalated === false, ref(r)); }

// V7-V9: difficulty vs tool-error evidence
{ const e = env({ probs: { simple: 0.9, moderate: 0.05, hard: 0.05 } }); const st = { level: 'cheap', difficulty: 'cheap', taskId: 1, escalated: false, warned: false };
  const msgs = [user('rename'), asst(), tool('edit', false), asst(), tool('edit', false), asst()];
  const r = await route({ reason: 'continuation', messages: msgs, state: st }, e);
  check('V7 easy task: 2 same-tool failures do NOT escalate (needs 3)', ref(r) === 'anthropic/claude-haiku-5-5' && r.state.escalated === false, ref(r)); }
{ const e = env(); const st = { level: 'cheap', difficulty: 'mid', taskId: 1, escalated: false, warned: false };
  const msgs = [user('debug'), asst(), tool('edit', false), asst(), tool('edit', false), asst()];
  const r = await route({ reason: 'continuation', messages: msgs, state: st }, e);
  check('V8 moderate task + 2 same-tool failures -> escalate to Terra once', ref(r) === 'openai-codex/gpt-6.1-terra' && r.state.escalated === true, ref(r)); }
{ const e = env(); const st = { level: 'mid', difficulty: 'mid', taskId: 1, escalated: true, warned: false };
  const msgs = [user('debug'), asst(), tool('edit', false), asst(), tool('edit', false), asst(), tool('edit', false), asst()];
  const r = await route({ reason: 'continuation', messages: msgs, state: st }, e);
  check('V9 no repeated escalation in same task (stays Terra)', ref(r) === 'openai-codex/gpt-6.1-terra' && r.state.level === 'mid', ref(r)); }

// V10: trailing-run semantics (historical failures do not count)
{ const e = env(); const st = { level: 'cheap', difficulty: 'mid', taskId: 1, escalated: false, warned: false };
  const msgs = [user('d'), asst(), tool('edit', false), asst(), tool('edit', false), asst(), tool('edit', true), asst()];
  const r = await route({ reason: 'continuation', messages: msgs, state: st }, e);
  check('V10 failures then success: no escalation (trailing run=0)', ref(r) === 'anthropic/claude-haiku-5-5', ref(r)); }
// V11: alternating tools are not stuck evidence
{ const e = env(); const st = { level: 'cheap', difficulty: 'mid', taskId: 1, escalated: false, warned: false };
  const msgs = [user('d'), asst(), tool('edit', false), asst(), tool('bash', false), asst()];
  const r = await route({ reason: 'continuation', messages: msgs, state: st }, e);
  check('V11 alternating failing tools do not count as stuck', ref(r) === 'anthropic/claude-haiku-5-5', ref(r)); }

// V12: affinity within a task (no classifier, no de-escalation)
{ const e = env({ probs: { simple: 0.99, moderate: 0.005, hard: 0.005 } }); const st = { level: 'strong', difficulty: 'strong', taskId: 1, escalated: true, warned: false };
  const r = await route({ reason: 'continuation', messages: [user('x'), asst(), tool('bash', true), asst()], state: st }, e);
  check('V12 same task keeps Sonnet, no classifier call', ref(r) === 'anthropic/claude-sonnet-5-5' && e.calls.classify === 0, ref(r)); }

// V13-V14: re-evaluation at new task with cache-aware downshift threshold
{ const e = env({ probs: { simple: 0.95, moderate: 0.03, hard: 0.02 } }); const st = { level: 'mid', difficulty: 'mid', taskId: 1, escalated: true, warned: false };
  const r = await route({ reason: 'user', messages: [user('a'), asst(), user('b')], state: st }, e);
  check('V13 new task, confident simple (0.95) -> downshift to Haiku', ref(r) === 'anthropic/claude-haiku-5-5', ref(r)); }
{ const e = env({ probs: { simple: 0.6, moderate: 0.3, hard: 0.1 } }); const st = { level: 'mid', difficulty: 'mid', taskId: 1, escalated: true, warned: false };
  const r = await route({ reason: 'user', messages: [user('a'), asst(), user('b')], state: st }, e);
  check('V14 new task, low-confidence simple (0.6) keeps Terra (cache protection)', ref(r) === 'openai-codex/gpt-6.1-terra', ref(r)); }
// V15: upshift at new task with moderate confidence
{ const e = env({ probs: { simple: 0.1, moderate: 0.3, hard: 0.6 } }); const st = { level: 'cheap', difficulty: 'cheap', taskId: 1, escalated: false, warned: false };
  const r = await route({ reason: 'user', messages: [user('a'), asst(), user('b')], state: st }, e);
  check('V15 new task, hard (0.6) upshifts to Sonnet and escalated resets', ref(r) === 'anthropic/claude-sonnet-5-5' && r.state.escalated === false, ref(r)); }

// V16: direct request -> cheap baseline, no state change, no classification
{ const e = env(); const r = await route({ reason: 'direct', messages: [user('resuma')] }, e);
  check('V16 direct -> Haiku, state undefined, no classify', ref(r) === 'anthropic/claude-haiku-5-5' && r.state === undefined && e.calls.classify === 0, ref(r)); }

// V17: context compatibility when switching Terra(openai-responses) -> Haiku(anthropic-messages), via pi-ai's transform
{ const ai = await jiti.import('C:/Users/igorb/.pi/agent/install/releases/1.9.0/node_modules/@earendil-works/pi-ai/dist/api/transform-messages.js');
  const terraTurn = { role: 'assistant', provider: 'openai-codex', api: 'openai-responses', model: 'gpt-6.1-terra', stopReason: 'toolUse', timestamp: 1,
    content: [ { type: 'thinking', thinking: 'plan the edit', thinkingSignature: 'SIG-OPENAI' }, { type: 'toolCall', id: 'call_abc|fc_1', name: 'edit', arguments: { path: 'a.ts' } } ] };
  const toolRes = { role: 'toolResult', toolCallId: 'call_abc|fc_1', toolName: 'edit', isError: false, timestamp: 2, content: [{ type: 'text', text: 'ok' }] };
  const haiku = { provider: 'anthropic', api: 'anthropic-messages', id: 'claude-haiku-5-5', input: ['text', 'image'] };
  const out = ai.transformMessages([user('fix it'), terraTurn, toolRes], haiku, (id) => id.replace(/[^a-zA-Z0-9_-]/g, '_').slice(0, 64));
  const asstOut = out.find((m) => m.role === 'assistant');
  const thinkingKept = (asstOut?.content ?? []).some((b) => b.type === 'thinking' && b.thinkingSignature === 'SIG-OPENAI');
  const toolOut = (asstOut?.content ?? []).find((b) => b.type === 'toolCall');
  const resOut = out.find((m) => m.role === 'toolResult');
  check('V17a foreign thinking signature NOT carried to Haiku', thinkingKept === false, { thinkingKept });
  check('V17b tool call id normalized and tool result id kept consistent', toolOut && resOut && toolOut.id === resOut.toolCallId, { call: toolOut?.id, result: resOut?.toolCallId });
  check('V17c tool name and arguments preserved', toolOut?.name === 'edit' && toolOut?.arguments?.path === 'a.ts', toolOut?.name);
}

const passed = results.filter((r) => r.pass).length;

// ---- v3 additions ----
{ // V20: escalation reason persisted in session state
  const e = env(); const st = { level: 'cheap', difficulty: 'mid', taskId: 1, escalated: false, warned: false };
  const msgs = [user('x'), asst(), tool('edit', false), tool('edit', false)];
  const r = await route({ reason: 'user', messages: msgs, state: st }, e);
  check('V20 escalation reason is persisted in state', r.state.escalated === true && typeof r.state.escalationReason === 'string' && r.state.escalationReason.includes('2 falhas cognitivas'), r.state.escalationReason); }
{ // V21: notification uses jev/auto identifier, no residual jev-candidate text
  const e = env(); const notes = e.calls.notify; const st = { level: 'cheap', difficulty: 'mid', taskId: 1, escalated: false, warned: false };
  await route({ reason: 'user', messages: [user('x'), asst(), tool('edit', false), tool('edit', false)], state: st }, e);
  const all = notes.map((n) => n.m).join(' | ');
  check('V21 notifications say jev/auto and never jev-candidate', all.includes('jev/auto') && !/jev-candidate/.test(all), all); }
{ // V22: classifier unavailable is persisted in state
  const e = env({ present: false }); const r = await route({ reason: 'user', messages: [user('a')], state: undefined }, e);
  check('V22 classifier unavailable persisted (classifierFailure=unavailable)', r.state.classifierFailure === 'unavailable', r.state.classifierFailure); }
{ // V23: classifier error is persisted and distinct from unavailable
  const e = env({ mode: 'error' }); const r = await route({ reason: 'user', messages: [user('a')], state: undefined }, e);
  check('V23 classifier error persisted (classifierFailure=error)', r.state.classifierFailure === 'error', r.state.classifierFailure); }
{ // V24: successful classification clears persisted failure
  const e = env(); const r = await route({ reason: 'user', messages: [user('a')], state: { level: 'cheap', difficulty: 'cheap', taskId: 0, escalated: false, warned: true, classifierFailure: 'error' } }, e);
  check('V24 successful classification clears classifierFailure', r.state.classifierFailure === null, r.state.classifierFailure); }
{ // V25 (negative control): operational failures (timeouts / rate limits) never escalate
  const e = env(); const st = { level: 'cheap', difficulty: 'mid', taskId: 1, escalated: false, warned: false };
  const opErr = (t) => ({ role: 'toolResult', toolName: 'bash', isError: true, content: [{ type: 'text', text: t }] });
  const msgs = [user('x'), asst(), opErr('Error: connect ECONNREFUSED 127.0.0.1:11434'), opErr('429 rate limit exceeded'), opErr('ETIMEDOUT after 30s')];
  const r = await route({ reason: 'user', messages: msgs, state: st }, e);
  check('V25 operational failures do not escalate', r.state.escalated === false && r.state.escalationReason === undefined, r.state.escalationReason); }
{ // V26 (negative control): cognitive failures with generic text do escalate
  const e = env(); const st = { level: 'cheap', difficulty: 'mid', taskId: 1, escalated: false, warned: false };
  const cog = (t) => ({ role: 'toolResult', toolName: 'edit', isError: true, content: [{ type: 'text', text: t }] });
  const msgs = [user('x'), asst(), cog('Could not find the exact text in file.ts'), cog('Could not find the exact text in file.ts')];
  const r = await route({ reason: 'user', messages: msgs, state: st }, e);
  check('V26 repeated cognitive edit failures escalate', r.state.escalated === true, r.state.escalationReason); }
{ // V27 (negative control): an operational failure breaks a run of cognitive failures
  const e = env(); const st = { level: 'cheap', difficulty: 'mid', taskId: 1, escalated: false, warned: false };
  const cog = (t) => ({ role: 'toolResult', toolName: 'edit', isError: true, content: [{ type: 'text', text: t }] });
  const op = { role: 'toolResult', toolName: 'edit', isError: true, content: [{ type: 'text', text: 'socket hang up' }] };
  const msgs = [user('x'), asst(), cog('no match'), op, cog('no match')];
  const r = await route({ reason: 'user', messages: msgs, state: st }, e);
  check('V27 operational failure interrupts the cognitive run (no escalation)', r.state.escalated === false, r.state.escalated); }
{ // V28: legacy state without new fields is accepted
  const e = env(); const legacy = { level: 'cheap', difficulty: 'cheap', taskId: 1, escalated: false, warned: false };
  const r = await route({ reason: 'user', messages: [user('x'), asst(), tool('edit', false), tool('edit', false), tool('edit', false)], state: legacy }, e);
  check('V28 legacy state without new fields routes without error', ref(r) !== undefined && r.state.escalated === true, ref(r)); }

console.log(JSON.stringify({ total: results.length, passed, failed: results.filter((r) => !r.pass), results }, null, 1));
