import { jiti } from './load.mjs';
const V2 = 'C:/Users/igorb/AppData/Local/Temp/tc-audit/candidate/jev-candidate-v2-applyready.ts';
let v; const pi = { on() {}, registerVirtualModel(x) { v = x; }, registerCommand() {}, registerTool() {}, registerProvider() {}, getSettings: () => ({}), appendEntry() {}, sendMessage() {}, sendUserMessage() {} };
(await jiti.import(V2)).default(pi);
const models = { 'anthropic/claude-haiku-5-5': { provider: 'anthropic', id: 'claude-haiku-5-5' }, 'openai-codex/gpt-6.1-terra': { provider: 'openai-codex', id: 'gpt-6.1-terra' }, 'anthropic/claude-sonnet-5-5': { provider: 'anthropic', id: 'claude-sonnet-5-5' } };
const notes = [];
const ctx = { modelRegistry: { find(p, id) { return models[`${p}/${id}`]; }, findOfType: () => ({ t: 1 }), classify: async () => ({ stopReason: 'stop', answers: { difficulty: { type: 'choice', probabilities: { simple: 0.1, moderate: 0.8, hard: 0.1 } } } }) }, ui: { notify: (m, l) => notes.push(l) } };
// legacy v1 state shape persisted in an existing session branch
const legacy = { phase: 'implementation', model: 'anthropic/claude-haiku-5-5' };
let out, err = null;
try { out = await v.route({ thinkingLevel: 'medium', reason: 'user', messages: [{ role: 'user', content: 'a' }, { role: 'assistant', content: [] }, { role: 'user', content: 'b' }], state: legacy }, ctx); } catch (e) { err = String(e.message); }
const pass = err === null && out?.model?.id === 'claude-terra' ? false : err === null && out?.state?.taskId === 2 && out?.state?.level === 'mid';
console.log(JSON.stringify({ name: 'V18 legacy v1 state migrates to a new task without error', pass: !!pass, error: err, routed: out ? `${out.model.provider}/${out.model.id}` : null, state: out?.state }, null, 1));
