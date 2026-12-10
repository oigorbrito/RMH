// Expected total cost per SUCCESSFUL task, using catalog tiers (models-store.json) and per-call token profiles
// measured from local session usage (not billing). Scenario calculator: parameters are explicit assumptions.
import { readFileSync } from 'node:fs';

const store = JSON.parse(readFileSync('C:/Users/igorb/.pi/agent/models-store.json', 'utf8'));
const pick = (prov, id) => (store[prov]?.models ?? []).find((m) => m.id === id);
const M = {
  haiku: pick('anthropic', 'claude-haiku-5-5'),
  terra: pick('openai-codex', 'gpt-6.1-terra'),
  sonnet: pick('anthropic', 'claude-sonnet-5-5'),
};
for (const [k, v] of Object.entries(M)) if (!v) throw new Error(`missing catalog entry ${k}`);

// Price for a call with prompt P (input+cache tokens). Tier chosen by prompt size (assumption).
function price(model, P) {
  const base = { in: model.cost.input, out: model.cost.output, cr: model.cost.cacheRead, cw: model.cost.cacheWrite };
  const tier = (model.cost.tiers ?? []).find((t) => P > t.inputTokensAbove);
  return tier ? { in: tier.input, out: tier.output, cr: tier.cacheRead, cw: tier.cacheWrite } : base;
}

// Measured per-call profile (local usage): new (uncached-written) tokens per call and output tokens.
// Terra reports cacheWrite=0 in local usage, so its new tokens are billed as input.
const PROFILE = {
  haiku: { newTokens: 9_700, newPriceKey: 'cw', out: 1_290 },
  terra: { newTokens: 3_200, newPriceKey: 'in', out: 430 },
  sonnet: { newTokens: 28_000, newPriceKey: 'cw', out: 1_550 },
};

/** Cost of one call with prompt P where `fresh` tokens are new this call (rest are cache reads). */
function callCost(key, P, fresh, out) {
  const p = price(M[key], P);
  const cached = Math.max(0, P - fresh);
  const freshPrice = PROFILE[key].newPriceKey === 'in' ? p.in : p.cw;
  return (cached * p.cr + fresh * freshPrice + out * p.out) / 1e6;
}

/** Switching to a model with an existing prompt P writes the whole prefix there once (cache miss). */
const switchCost = (key, P) => callCost(key, P, P, 0);

/** Cost of a task of N calls, prompt starting at P0 and growing by G per call, on a single model. */
function singleModelTask(key, N, P0, G) {
  let total = switchCost(key, P0); // first request writes the prefix
  for (let i = 0; i < N; i++) {
    const P = P0 + i * G;
    total += callCost(key, P, i === 0 ? 0 : PROFILE[key].newTokens, PROFILE[key].out);
  }
  return total;
}

/**
 * Candidate C: start on haiku; if the classifier says complex (prob q) start on `target` (switch at P0);
 * mid-task escalation with prob e at call k (switch prefix at P_k), then the remainder on target.
 * Classification cost: ~4.2k input tokens at the OpenRouter classifier price (0.042/M, catalog).
 */
function candidateTask({ N, P0, G, q, e, k, target, classifierCostUsd = 0.00018 }) {
  const startHaiku = (n) => singleModelTask('haiku', n, P0, G);
  const cost = (keyEsc) => {
    // path 1: complex from the start -> target only
    const complexPath = singleModelTask(keyEsc, N, P0, G);
    // path 2: simple start on haiku; mid-task escalation at call k with prob e (otherwise all haiku)
    const pre = (() => {
      let t = switchCost('haiku', P0);
      for (let i = 0; i < k; i++) t += callCost('haiku', P0 + i * G, i === 0 ? 0 : PROFILE.haiku.newTokens, PROFILE.haiku.out);
      return t;
    })();
    const Pk = P0 + k * G;
    const post = switchCost(keyEsc, Pk) + (() => {
      let t = 0;
      for (let i = k; i < N; i++) t += callCost(keyEsc, P0 + i * G, PROFILE[keyEsc].newTokens, PROFILE[keyEsc].out);
      return t;
    })();
    const noEsc = startHaiku(N);
    return { complexPath, escPath: pre + post, noEsc };
  };
  const c = cost(target);
  const expected = q * c.complexPath + (1 - q) * ((1 - e) * c.noEsc + e * c.escPath);
  return expected + classifierCostUsd;
}

// Scenario grid. Assumptions (explicit, not measured per task): N calls, prompt P0 and growth G per call.
const scenarios = [
  { name: 'short task (N=8, P0=60k, G=9.7k)', N: 8, P0: 60_000, G: 9_700 },
  { name: 'long task (N=30, P0=150k, G=9.7k)', N: 30, P0: 150_000, G: 9_700 },
];
const out = {};
for (const s of scenarios) {
  const row = {
    haiku_only: singleModelTask('haiku', s.N, s.P0, s.G),
    terra_only: singleModelTask('terra', s.N, s.P0, s.G),
    sonnet_only: singleModelTask('sonnet', s.N, s.P0, s.G),
  };
  row.candidate_C_to_terra = candidateTask({ ...s, q: 0.3, e: 0.2, k: Math.floor(s.N / 3), target: 'terra' });
  row.candidate_C_to_sonnet = candidateTask({ ...s, q: 0.3, e: 0.2, k: Math.floor(s.N / 3), target: 'sonnet' });
  out[s.name] = Object.fromEntries(Object.entries(row).map(([k, v]) => [k, +v.toFixed(4)]));
}
console.log(JSON.stringify({ catalogTiers: { haiku: M.haiku.cost.tiers, terra: M.terra.cost.tiers, sonnet: M.sonnet.cost.tiers }, perTaskUsd_perAttempt: out }, null, 1));

// Break-even on expected cost PER SUCCESS: policy wins iff E_C / s_C < E_H / p_H.
// Here E_* are per-attempt expected costs (above) and p/s are success probabilities supplied by the caller.
export function cheaperPerSuccess({ E_H, p_H, E_C, s_C }) {
  return (E_C / s_C) < (E_H / p_H);
}
export function breakEvenPH({ E_H, E_C, s_C }) {
  // minimum p_H at which the policy is cheaper per success: p_H > E_H * s_C / E_C
  return (E_H * s_C) / E_C;
}
