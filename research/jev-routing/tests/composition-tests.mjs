// Strict offline tests for jev-router (T12) and jev <-> pi-router composition (T14). No network, no inference.
import { jiti } from './load.mjs';

const JEV = 'C:/Users/igorb/.pi/agent/extensions/jev-router.ts';
const ROUTER = 'C:/Users/igorb/.pi/agent/npm/node_modules/pi-router/index.ts';
const results = [];
const check = (name, ok, detail) => results.push({ name, pass: ok === true, detail: detail === undefined ? null : detail });

const catalog = {
  'anthropic/claude-haiku-5-5': { provider: 'anthropic', id: 'claude-haiku-5-5', api: 'anthropic-messages', contextWindow: 1000000, maxTokens: 128000, input: ['text', 'image'], reasoning: true, cost: { input: 0.1, output: 0.5, cacheRead: 0.01, cacheWrite: 0.125 } },
  'anthropic/claude-sonnet-5-5': { provider: 'anthropic', id: 'claude-sonnet-5-5', api: 'anthropic-messages', contextWindow: 1000000, maxTokens: 128000, input: ['text', 'image'], reasoning: true, cost: { input: 2, output: 10, cacheRead: 0.1, cacheWrite: 2.5 } },
  'openai-codex/gpt-6.1-terra': { provider: 'openai-codex', id: 'gpt-6.1-terra', api: 'openai-responses', contextWindow: 500000, maxTokens: 128000, input: ['text', 'image'], reasoning: true, cost: { input: 1, output: 5, cacheRead: 0.05, cacheWrite: 1.25 } },
};

function registryFrom(map) {
  return {
    find(provider, id) { return map[`${provider}/${id}`]; },
    findOfType() { return undefined; },
    async classify() { return { stopReason: 'error' }; },
  };
}
const user = (text) => ({ role: 'user', content: text });

async function loadJev() {
  let virtual;
  const pi = { on() {}, registerVirtualModel(v) { virtual = v; }, registerCommand() {}, registerTool() {}, registerProvider() {}, getSettings: () => ({}), appendEntry() {}, sendMessage() {}, sendUserMessage() {} };
  (await jiti.import(JEV)).default(pi);
  return virtual;
}

// ---------- T12 (strict) ----------
{
  const virtual = await loadJev();
  // Planner missing from catalog: complex path (classifier says complex via state) -> must throw, not silently fall back.
  const reg = registryFrom({ 'anthropic/claude-haiku-5-5': catalog['anthropic/claude-haiku-5-5'] });
  reg.findOfType = () => ({ type: 'classifier' });
  reg.classify = async () => ({ stopReason: 'stop', answers: { complexity: { type: 'choice', probabilities: { complex: 0.95 } } } });
  let err = null, model = null;
  try { model = await virtual.route({ reason: 'user', messages: [user('refatore tudo')], thinkingLevel: 'medium' }, { modelRegistry: reg }); } catch (e) { err = String(e.message); }
  check('T12a planner missing from catalog throws (exact error)', err !== null && /Model anthropic\/claude-sonnet-5-5 is not in the catalog/.test(err) && model === null, err ?? `returned ${model?.model?.id}`);

  // Direct route returns exactly Haiku (identity, provider and id)
  const reg2 = registryFrom({ 'anthropic/claude-haiku-5-5': catalog['anthropic/claude-haiku-5-5'] });
  const r = await virtual.route({ reason: 'direct', messages: [user('resuma')], thinkingLevel: 'low' }, { modelRegistry: reg2 });
  check('T12b direct route returns exact Haiku object', r.model === catalog['anthropic/claude-haiku-5-5'], `${r.model?.provider}/${r.model?.id}`);

  // Classifier error must NOT throw; must return standard planner (exact)
  const reg3 = registryFrom({ ...catalog });
  reg3.findOfType = () => ({ type: 'classifier' });
  reg3.classify = async () => ({ stopReason: 'error' });
  const r3 = await virtual.route({ reason: 'user', messages: [user('x')], thinkingLevel: 'medium' }, { modelRegistry: reg3 });
  check('T12c classifier error -> exact Terra planner, no throw', r3.model === catalog['openai-codex/gpt-6.1-terra'], `${r3.model?.provider}/${r3.model?.id}`);
}

// ---------- T14 (composition) ----------
{
  const virtual = await loadJev();
  const router = await jiti.import(ROUTER);

  // Physical catalog as pi would see it, plus the jev virtual entry itself
  const allModels = [
    catalog['anthropic/claude-haiku-5-5'],
    {
      provider: 'openrouter', id: 'anthropic/claude-haiku-5.5', api: 'openai-completions', contextWindow: 1000000, maxTokens: 128000, input: ['text', 'image'], reasoning: true,
      cost: { input: 0.1, output: 0.5, cacheRead: 0.01, cacheWrite: 0.125 },
    },
    { provider: 'jev', id: 'auto', api: 'pi-virtual', contextWindow: 272000, maxTokens: 128000, input: ['text', 'image'], reasoning: true, cost: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0 } },
  ];

  const modelMap = router.buildModelMap(allModels);
  check('T14a buildModelMap indexes physical models', modelMap.has('claude-haiku-5-5@anthropic') && modelMap.has('anthropic/claude-haiku-5.5@openrouter'), [...modelMap.keys()].join(','));
  check('T14b RISK CONFIRMED: buildModelMap admits the jev virtual model (api pi-virtual)', modelMap.has('auto@jev'), modelMap.has('auto@jev') ? 'virtual model admitted as a channel candidate' : 'excluded');

  // Mirror a router/* model from a config that uses only authenticated channels
  const cfg = {
    strategy: 'channelFirst', auto: false, sticky: true, sortBy: 'manual',
    models: [{ id: 'coding-cheap', channels: ['anthropic', 'openrouter'], modelByChannel: { openrouter: 'anthropic/claude-haiku-5.5' } }],
  };
  const mirrors = router.createMirrorModels(cfg.models, modelMap, []);
  const routerModel = mirrors.find((m) => m.provider === 'router' ? m.id === 'coding-cheap' : m.id === 'coding-cheap');
  check('T14c createMirrorModels yields a router model', !!routerModel, mirrors.map((m) => `${m.provider}/${m.id}:${m.api}`).join(' | '));
  if (routerModel) {
    check('T14d router model is PHYSICAL (api pi-router, not pi-virtual)', routerModel.api === 'pi-router' && routerModel.api !== 'pi-virtual', routerModel.api);
    // Current jev targets are hard-coded constants: even with router/<id> in the registry, direct routing still picks Haiku.
    const reg = registryFrom({ 'anthropic/claude-haiku-5-5': catalog['anthropic/claude-haiku-5-5'], 'router/coding-cheap': { ...routerModel, provider: 'router' } });
    const r = await virtual.route({ reason: 'direct', messages: [user('x')], thinkingLevel: 'low' }, { modelRegistry: reg });
    check('T14e current jev cannot reach router/<id> without code change (hard-coded Haiku)', r.model?.provider === 'anthropic' && r.model?.id === 'claude-haiku-5-5', `${r.model?.provider}/${r.model?.id}`);
  }

  // Channel priority without price: sortBy manual must keep configured order even if catalog cost says otherwise
  try {
    const { __testCreateRouterState, __testRunWithRouterState, determineChannelOrder } = router;
    const order = __testRunWithRouterState(__testCreateRouterState(), () => determineChannelOrder('coding-cheap', cfg.models[0], { ...cfg, sortBy: 'manual' }, true));
    check('T14f manual priority keeps configured channel order (anthropic before openrouter)', Array.isArray(order) && order.length === 2 && order[0].includes('anthropic') && order[1].includes('openrouter'), JSON.stringify(order));
  } catch (e) {
    check('T14f manual priority order', false, `error: ${String(e.message).slice(0, 160)}`);
  }
}

const passed = results.filter((r) => r.pass).length;
console.log(JSON.stringify({ total: results.length, passed, failed: results.filter((r) => !r.pass), results }, null, 1));
