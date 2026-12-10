// CANDIDATE POLICY (audit prototype, not installed). Economic start + escalation on evidence.
// Differences from ~/.pi/agent/extensions/jev-router.ts:
//  - Classifier reached through the already-authenticated OpenRouter provider (existing key).
//  - Default for simple tasks and for classifier failure: cheap implementer (Haiku), not the planner.
//  - Escalation (one-way, persisted) on: classifier "complex", or >= 2 failed tool results in the current turn.
//  - Operational failures (model error / rate limit) do NOT escalate capability; they are left to Pi retries.
import type { Message } from "@earendil-works/pi-ai";
import type { ExtensionAPI, ExtensionContext, ModelRoute, ModelRouteRequest } from "@earendil-works/pi-coding-agent";

const CHEAP = "anthropic/claude-haiku-5-5";
const ESCALATED = "anthropic/claude-sonnet-5-5";
const CLASSIFIER = { provider: "openrouter", id: "~typesafe/jev-latest" };
const FAILED_TOOL_THRESHOLD = 2;

interface CandState { phase: "cheap" | "escalated"; model: string }
type Req = ModelRouteRequest<CandState>;

function routeTo(request: Req, ctx: ExtensionContext, ref: string, state?: CandState): ModelRoute<CandState> {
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

/** Failed tool results since the last user message (difficulty evidence; not operational errors). */
function failedToolsThisTurn(messages: readonly Message[]): number {
	const lastUser = messages.findLastIndex((m) => m.role === "user");
	return messages.slice(lastUser + 1).filter((m) => m.role === "toolResult" && m.isError).length;
}

async function classifyComplex(ctx: ExtensionContext, messages: readonly Message[], signal?: AbortSignal): Promise<boolean> {
	const jev = ctx.modelRegistry.findOfType("classifier", CLASSIFIER.provider, CLASSIFIER.id);
	if (!jev) return false;
	const result = await ctx.modelRegistry.classify(jev, {
		state: { prompt: lastUserText(messages).slice(0, 16_000) },
		questions: {
			complexity: {
				type: "choice",
				instructions: "How demanding is the software engineering work requested in `prompt`?",
				criteria: {
					standard: "Ordinary features, fixes, reviews, or questions",
					complex: "Subtle design, cross-cutting changes, or hard debugging",
				},
			},
		},
	}, { signal });
	const answer = result.stopReason === "stop" ? result.answers.complexity : undefined;
	return answer?.type === "choice" && (answer.probabilities.complex ?? 0) >= 0.5;
}

export default function (pi: ExtensionAPI) {
	pi.registerVirtualModel<CandState>({
		provider: "jev-cand",
		id: "auto",
		name: "Auto (candidate: cheap start, escalate on evidence)",
		thinkingLevels: ["low", "medium", "high", "xhigh"],
		contextWindow: 1_000_000,
		maxTokens: 128_000,
		async route(request, ctx) {
			if (request.reason === "direct") return routeTo(request, ctx, CHEAP);
			const state = request.state;
			if (!state) {
				const complex = await classifyComplex(ctx, request.messages, request.signal);
				const next: CandState = complex ? { phase: "escalated", model: ESCALATED } : { phase: "cheap", model: CHEAP };
				return routeTo(request, ctx, next.model, next);
			}
			if (state.phase === "cheap" && failedToolsThisTurn(request.messages) >= FAILED_TOOL_THRESHOLD) {
				const next: CandState = { phase: "escalated", model: ESCALATED };
				return routeTo(request, ctx, next.model, next);
			}
			return routeTo(request, ctx, state.model, state);
		},
	});
}
