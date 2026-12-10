import { jiti } from './load.mjs';
const reg = {};
const pi = { on() {}, registerVirtualModel(m) { reg.virtual = m; }, registerCommand() {}, registerTool() {}, registerProvider() {}, getSettings: () => ({}), appendEntry() {}, sendMessage() {}, sendUserMessage() {} };
const f = (await jiti.import('C:/Users/igorb/.pi/agent/extensions/jev-router.ts')).default;
f(pi);
const v = reg.virtual;
console.log(JSON.stringify({ provider: v.provider, id: v.id, contextWindow: v.contextWindow, maxTokens: v.maxTokens, thinkingLevels: v.thinkingLevels, hasRoute: typeof v.route === 'function' }));
