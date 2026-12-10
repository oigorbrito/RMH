// CANDIDATE v3 (audit prototype; NOT installed). Identifier: jev/auto. Three levels, evidence-based escalation, cache-aware re-evaluation.
// Diff intent vs ~/.pi/agent/extensions/jev-router.ts (sha256 05bed21b...):
//  - classifier: 3-level difficulty question with explicit criteria, via openrouter/~typesafe/jev-latest (existing key)
//  - classification runs once per TASK (per user message), not once per session
//  - classifier unavailable/error -> explicit baseline (cheap) + one-time warning
//  - mid-task escalation only on TRAILING consecutive failures of the SAME tool, combined with difficulty
//    (difficulty >= mid, or >= 3 failures); at most one escalation per task
//  - operational failures (retry with `failed`) never change capability level
//  - re-evaluation at new tasks; downshift only with high confidence (protects prompt cache)
//  - direct requests (summaries/compaction) use the cheap baseline without state
import type { Message } from "@earendil-works/pi-ai";
import type { ExtensionAPI, ExtensionContext, ModelRoute, ModelRouteRequest } from "@earendil-works/pi-coding-agent";

export type Level = "cheap" | "mid" | "strong";
export const TARGET: Record<Level, string> = {
	cheap: "router/claude-haiku-5-5",
	mid: "router/gpt-6.1-terra",
	strong: "router/claude-sonnet-5-5",
};
const RANK: Record<Level, number> = { cheap: 0, mid: 1, strong: 2 };
const UP: Record<Level, Level> = { cheap: "mid", mid: "strong", strong: "strong" };
export const CLASSIFIER = { provider: "openrouter", id: "~typesafe/jev-latest" };
export const STUCK_TOOL_FAILURES = 2;     // consecutive same-tool failures needed as evidence
export const STUCK_TOOL_FAILURES_EASY = 3; // stricter bar when the task was classified cheap
export const UPSHIFT_CONFIDENCE = 0.5;
export const DOWNSHIFT_CONFIDENCE = 0.8;

export interface CandState {
	level: Level;          // capability level in force for this task
	difficulty: Level;     // classifier result for this task
	taskId: number;        // index of the user message that started the task
	escalated: boolean;    // one escalation per task
	warned: boolean;       // classifier-failure warning already shown this session
	escalationReason?: string;                           // persisted motivo do escalonamento (task in force)
	classifierFailure?: "unavailable" | "error" | null; // persisted classifier outcome for this task
}
type Req = ModelRouteRequest<CandState>;

function routeTo(request: Req, ctx: ExtensionContext, level: Level, state: CandState): ModelRoute<CandState> {
	const ref = TARGET[level];
	const [provider, ...rest] = ref.split("/");
	const model = ctx.modelRegistry.find(provider, rest.join("/"));
	if (!model) throw new Error(`Model ${ref} is not in the catalog`);
	return { model, thinkingLevel: request.thinkingLevel, state };
}

function lastUserText(messages: readonly Message[]): string {
	const content = messages.filter((m) => m.role === "user").at(-1)?.content ?? "";
	if (typeof content === "string") return content;
	return content.flatMap((b) => (b.type === "text" ? [b.text] : [])).join("\n");
}

/**
 * Operational failures: infrastructure or environment errors. They say nothing about task difficulty,
 * so they never count as cognitive evidence and they end a run of cognitive failures.
 */
export const OPERATIONAL_ERROR = /ECONNREFUSED|ECONNRESET|ETIMEDOUT|ENOTFOUND|EAI_AGAIN|socket hang up|timed? ?out|rate.?limit|overloaded|\b(429|502|503|504)\b|EACCES|EPERM|ENOSPC|command not found|spawn .* ENOENT/i;

function resultText(r: Message): string {
	const content = (r as { content?: unknown }).content;
	if (typeof content === "string") return content;
	if (!Array.isArray(content)) return "";
	return content.flatMap((b: { type?: string; text?: string }) => (b.type === "text" && b.text ? [b.text] : [])).join("\n");
}

/** Trailing run of COGNITIVE failed tool results of the SAME tool name (latest failures only). */
export function trailingSameToolFailures(messages: readonly Message[]): number {
	const lastUser = messages.findLastIndex((m) => m.role === "user");
	const results = messages.slice(lastUser + 1).filter((m) => m.role === "toolResult");
	let run = 0;
	let name: string | undefined;
	for (let i = results.length - 1; i >= 0; i--) {
		const r = results[i];
		if (!r.isError) break;
		if (OPERATIONAL_ERROR.test(resultText(r))) break;
		if (name === undefined) name = r.toolName;
		if (r.toolName !== name) break;
		run++;
	}
	return run;
}

export function taskIdOf(messages: readonly Message[]): number {
	return messages.filter((m) => m.role === "user").length;
}

type Classification = { level: Level; confidence: number } | "unavailable" | "error";

async function classifyDifficulty(ctx: ExtensionContext, messages: readonly Message[], signal?: AbortSignal): Promise<Classification> {
	const jev = ctx.modelRegistry.findOfType("classifier", CLASSIFIER.provider, CLASSIFIER.id);
	if (!jev) return "unavailable";
	const result = await ctx.modelRegistry.classify(jev, {
		state: { prompt: lastUserText(messages).slice(0, 16_000) },
		questions: {
			difficulty: {
				type: "choice",
				instructions: "How hard is the software engineering task in `prompt` for a coding agent that edits a repository and runs tools?",
				criteria: {
					simple: "A single, well-specified change or question in one or two files; no design decisions; expected few tool calls.",
					moderate: "Several files or a debugging task with a clear reproduction; requires reasoning about existing code but no new architecture.",
					hard: "Cross-cutting or ambiguous design, concurrency/security-sensitive changes, or debugging with no clear reproduction.",
				},
			},
		},
	}, { signal });
	if (result.stopReason !== "stop") return "error";
	const answer = result.answers.difficulty;
	if (answer?.type !== "choice") return "error";
	const p = answer.probabilities as Record<string, number>;
	const order: Level[] = ["cheap", "mid", "strong"];
	const keys: Record<Level, string> = { cheap: "simple", mid: "moderate", strong: "hard" };
	let best: Level = "cheap";
	for (const l of order) if ((p[keys[l]] ?? 0) > (p[keys[best]] ?? 0)) best = l; // ties keep lower level
	return { level: best, confidence: p[keys[best]] ?? 0 };
}

export default function (pi: ExtensionAPI) {
	pi.registerVirtualModel<CandState>({
		provider: "jev",
		id: "auto",
		name: "Auto (jev/auto: cheap start, evidence-based escalation)",
		thinkingLevels: ["low", "medium", "high", "xhigh"],
		contextWindow: 1_000_000,
		maxTokens: 128_000,
		async route(request, ctx) {
			// Summaries/compaction: explicit cheap baseline, no classification, no state change.
			if (request.reason === "direct") return { model: ctx.modelRegistry.find("anthropic", "claude-haiku-5-5")!, thinkingLevel: request.thinkingLevel };

			const prior = request.state;
			const taskId = taskIdOf(request.messages);
			const warned = prior?.warned ?? false;

			// Operational failure: keep the same capability level; Pi's retry handles transport errors.
			if (request.reason === "retry" && request.failed && prior) {
				return routeTo(request, ctx, prior.level, prior);
			}

			// New task: classify and re-evaluate.
			if (!prior || prior.taskId !== taskId) {
				const cls = await classifyDifficulty(ctx, request.messages, request.signal);
				if (cls === "unavailable" || cls === "error") {
					const notify = !warned;
					if (notify) ctx.ui?.notify?.(`jev/auto: classificador ${cls === "error" ? "com falha" : "indisponível"}; tarefa usa a baseline explícita (cheap).`, "warning");
					const state: CandState = { level: "cheap", difficulty: "cheap", taskId, escalated: false, warned: warned || notify, classifierFailure: cls, escalationReason: undefined };
					return routeTo(request, ctx, "cheap", state);
				}
				let level = cls.level;
				const current = prior?.level ?? "cheap";
				// Downshift only with high confidence: a switch rewrites the prompt cache for the whole prefix.
				if (RANK[level] < RANK[current] && cls.confidence < DOWNSHIFT_CONFIDENCE) level = current;
				const state: CandState = { level, difficulty: cls.level, taskId, escalated: false, warned, classifierFailure: null, escalationReason: undefined };
				return routeTo(request, ctx, level, state);
			}

			// Same task: affinity. Escalate only with stuck evidence, once per task.
			let level = prior.level;
			let escalated = prior.escalated;
			let escalationReason = prior.escalationReason;
			if (!prior.escalated && level !== "strong") {
				const run = trailingSameToolFailures(request.messages);
				const bar = prior.difficulty === "cheap" ? STUCK_TOOL_FAILURES_EASY : STUCK_TOOL_FAILURES;
				if (run >= bar) {
					level = UP[level];
					escalated = true;
					escalationReason = `${run} falhas cognitivas consecutivas da mesma ferramenta (classificação ${prior.difficulty})`;
					ctx.ui?.notify?.(`jev/auto: escalonamento para ${level}: ${escalationReason}.`, "info");
				}
			}
			return routeTo(request, ctx, level, { ...prior, level, escalated, escalationReason });
		},
	});
}
