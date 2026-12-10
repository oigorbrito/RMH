/**
 * Jev router (mixed providers, cost-optimized) - a virtual model that plans on the best
 * cost/benefit model per complexity tier, across providers, and implements on a cheap model.
 *
 * Registers `jev/auto`:
 *
 * - Planning (complex): Claude Sonnet 5.5 - ties gpt-6.1/6.2-sol on price but with 1M context
 *   vs 500K.
 * - Planning (standard): GPT-6.1 Terra - cheapest mid tier, with larger context and cheaper
 *   cache than Claude Haiku 4.5 at the same input/output price. The Jev classifier rates the
 *   first user message; if Jev is unavailable, the standard planner is used.
 * - Implementation: Claude Haiku 5.5 - ties gpt-6-luna on price (0.10 / 0.50 per million tokens)
 *   but with 1M context vs 272K.
 *
 * The planning model explores, plans, and makes the first edit. After the first successful `edit`
 * or `write` tool call, the next request of the same turn goes to the implementer, and the
 * session stays there. Requests outside the agent loop, such as compaction summaries, go to the
 * implementer.
 *
 * Edit the constants below to change the models. Model refs use "provider/id". Prices checked
 * against ~/.pi/agent/models-store.json; re-check before changing models, since catalogs and
 * prices change over time.
 *
 * Usage: place in ~/.pi/agent/extensions/ (auto-loaded), then select jev/auto in /model.
 */

import type { Message } from "@earendil-works/pi-ai";
import type { ExtensionAPI, ExtensionContext, ModelRoute, ModelRouteRequest } from "@earendil-works/pi-coding-agent";

const COMPLEX_PLANNER = "anthropic/claude-sonnet-5-5";
const STANDARD_PLANNER = "openai-codex/gpt-6.1-terra";
const IMPLEMENTER = "anthropic/claude-haiku-5-5";

/** Tools whose successful result means implementation has started. */
const EDIT_TOOLS = new Set(["edit", "write"]);

interface JevState {
	phase: "planning" | "implementation";
	/** Model ref ("provider/id") for this phase. */
	model: string;
}

type JevRequest = ModelRouteRequest<JevState>;

function routeTo(request: JevRequest, ctx: ExtensionContext, ref: string, state?: JevState): ModelRoute<JevState> {
	const [provider, ...rest] = ref.split("/");
	const id = rest.join("/");
	const model = ctx.modelRegistry.find(provider, id);
	if (!model) throw new Error(`Model ${ref} is not in the catalog`);
	return { model, thinkingLevel: request.thinkingLevel, state };
}

function lastUserText(messages: readonly Message[]): string {
	const content = messages.filter((message) => message.role === "user").at(-1)?.content ?? "";
	if (typeof content === "string") return content;
	return content.flatMap((block) => (block.type === "text" ? [block.text] : [])).join("\n");
}

/** Whether a tool call since the last user message edited a file successfully. */
function editedThisTurn(messages: readonly Message[]): boolean {
	const lastUser = messages.findLastIndex((message) => message.role === "user");
	return messages
		.slice(lastUser + 1)
		.some((message) => message.role === "toolResult" && EDIT_TOOLS.has(message.toolName) && !message.isError);
}

/** Planning model for a new session: Sonnet for complex work, Terra otherwise or when Jev is unavailable. */
async function choosePlanningModel(request: JevRequest, ctx: ExtensionContext): Promise<string> {
	// Keep a planning model the session already uses, so switching to jev/auto costs no cache miss.
	const previous = request.previous?.model;
	if (previous) {
		const ref = `${previous.provider}/${previous.id}`;
		if (ref === COMPLEX_PLANNER || ref === STANDARD_PLANNER) return ref;
	}

	const jev = ctx.modelRegistry.findOfType("classifier", "typesafe", "jev-latest");
	if (!jev) return STANDARD_PLANNER;
	const result = await ctx.modelRegistry.classify(
		jev,
		{
			state: { prompt: lastUserText(request.messages).slice(0, 16_000) },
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
		},
		{ signal: request.signal },
	);
	const answer = result.stopReason === "stop" ? result.answers.complexity : undefined;
	return answer?.type === "choice" && (answer.probabilities.complex ?? 0) >= 0.5
		? COMPLEX_PLANNER
		: STANDARD_PLANNER;
}

export default function (pi: ExtensionAPI) {
	pi.registerVirtualModel<JevState>({
		provider: "jev",
		id: "auto",
		name: "Auto (Jev, mixed)",
		thinkingLevels: ["low", "medium", "high", "xhigh"],
		// Shown before the first response; the routed models have similar limits.
		contextWindow: 272_000,
		maxTokens: 128_000,
		async route(request, ctx) {
			if (request.reason === "direct") return routeTo(request, ctx, IMPLEMENTER);
			const state = request.state;
			if (!state) {
				const model = await choosePlanningModel(request, ctx);
				return routeTo(request, ctx, model, { phase: "planning", model });
			}
			// The planning model made the first edit: hand the rest of the work to Luna.
			if (state.phase === "planning" && editedThisTurn(request.messages)) {
				return routeTo(request, ctx, IMPLEMENTER, { phase: "implementation", model: IMPLEMENTER });
			}
			return routeTo(request, ctx, state.model);
		},
	});
}
