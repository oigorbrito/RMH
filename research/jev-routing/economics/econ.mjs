// Catalog prices (USD per 1M tokens) read from models-store.json. Catalog != billed cost.
const st = (await import('node:fs')).readFileSync('C:/Users/igorb/.pi/agent/models-store.json', 'utf8');
const store = JSON.parse(st);
const pick = (prov, id) => (store[prov]?.models ?? []).find((m) => m.id === id);
const opts = {
  haiku: pick('anthropic', 'claude-haiku-5-5'),
  sonnet: pick('anthropic', 'claude-sonnet-5-5'),
  terra_codex: pick('openai-codex', 'gpt-6.1-terra'),
  terra_openrouter: pick('openrouter', 'openai/gpt-6.1-terra'),
  ollama_qwen: pick('ollama', 'qwen2.5-coder:3b'),
};
const out = {};
for (const [k, m] of Object.entries(opts)) {
  if (!m) { out[k] = 'not in catalog'; continue; }
  out[k] = { window: m.contextWindow, max: m.maxTokens, base: m.cost, tiers: m.cost?.tiers ?? [] };
}
console.log(JSON.stringify(out, null, 1));
const h = opts.haiku.cost, s = opts.sonnet.cost, t = opts.terra_codex.cost;
const ratio = (a, b) => (a / b).toFixed(2);
console.log('RATIOS vs Haiku base (<=100k):', JSON.stringify({
  terra_in: ratio(t.input, h.input), terra_out: ratio(t.output, h.output), terra_cacheRead: ratio(t.cacheRead, h.cacheRead), terra_cacheWrite: ratio(t.cacheWrite, h.cacheWrite),
  sonnet_in: ratio(s.input, h.input), sonnet_out: ratio(s.output, h.output), sonnet_cacheRead: ratio(s.cacheRead, h.cacheRead), sonnet_cacheWrite: ratio(s.cacheWrite, h.cacheWrite),
}));
const hT = opts.haiku.cost.tiers[0];
console.log('Haiku tier >100k input:', JSON.stringify(hT), '| Terra tier >272k:', JSON.stringify(opts.terra_codex.cost.tiers[0]));
// Equilibrium: jev plan (planner share s of tokens at price ratio r) vs Haiku-only with k expected attempts
const eq = (r, sShare) => sShare * r + (1 - sShare);
console.log('blended multiplier m(r,s) for Terra (r=10):', [0.2, 0.3, 0.5].map((sh) => `s=${sh}:${eq(10, sh).toFixed(2)}`).join(' '));
console.log('blended multiplier m(r,s) for Sonnet (r=20):', [0.2, 0.3, 0.5].map((sh) => `s=${sh}:${eq(20, sh).toFixed(2)}`).join(' '));
// Cache transition cost: prefix P tokens written into Haiku cache once (<=100k tier)
for (const P of [50000, 100000, 150000]) {
  const tier = P > 100000 ? hT : h;
  console.log(`transition cache write P=${P}: $${((P / 1e6) * tier.cacheWrite).toFixed(5)} (Haiku cacheWrite ${tier.cacheWrite}/M)`);
}
// Classifier cost if it were reachable (openrouter catalog price 0.042/M in, out 0)
const clsTokens = 4000 + 200;
console.log(`classifier per session (<=16k chars prompt ~4k tok + ~200 instr), openrouter price: $${((clsTokens / 1e6) * 0.042).toFixed(6)}`);
