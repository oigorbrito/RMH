"""Local preflight guards for simulator-only OpenRouter requests.

Input sizing uses serialized UTF-8 prompt bytes as a deliberately conservative proxy,
not the provider's tokenizer. Output token caps are sent in the provider request body.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from fractions import Fraction as F
from typing import Any

from scripts.policy_eval import money


class RequestLimitError(RuntimeError):
    """A request was rejected locally before dispatch, or exceeded its local envelope."""


def input_prompt_bytes(payload: dict[str, Any]) -> int:
    messages = payload.get("messages")
    tools = payload.get("tools", [])
    if not isinstance(messages, list) or not isinstance(tools, list):
        raise RequestLimitError("request messages/tools missing")
    encoded = json.dumps(
        {"messages": messages, "tools": tools},
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    return len(encoded)


@dataclass
class RequestBudget:
    max_input_tokens: int
    max_output_tokens: int
    max_calls: int
    max_concurrency: int
    request_reserve: F
    attempt_cap: F
    calls_reserved: int = 0
    reserved_total: F = F(0)
    in_flight: int = 0
    input_bytes_seen: list[int] = field(default_factory=list)
    overrun_seen: bool = False
    limit_violation_seen: bool = False

    def __post_init__(self) -> None:
        if (type(self.max_input_tokens) is not int or self.max_input_tokens < 1
                or type(self.max_output_tokens) is not int or self.max_output_tokens < 1
                or type(self.max_calls) is not int or self.max_calls < 1
                or type(self.max_concurrency) is not int or self.max_concurrency != 1):
            raise ValueError("invalid request limits; concurrency must be exactly one")
        money(self.request_reserve)
        money(self.attempt_cap)
        if self.request_reserve <= 0 or self.attempt_cap < self.request_reserve * self.max_calls:
            raise ValueError("attempt reservation does not cover every request slot")
    def reserve(self, payload: dict[str, Any]) -> tuple[int, int]:
        if self.in_flight >= self.max_concurrency:
            raise RequestLimitError("request concurrency limit reached")
        if self.calls_reserved >= self.max_calls:
            raise RequestLimitError("maximum provider calls per attempt reached")
        if self.overrun_seen:
            raise RequestLimitError("prior per-request reservation overrun")
        output_limit = payload.get("max_tokens", payload.get("max_completion_tokens"))
        if type(output_limit) is not int or output_limit != self.max_output_tokens:
            raise RequestLimitError("output token limit missing or changed")
        prompt_bytes = input_prompt_bytes(payload)
        if prompt_bytes > self.max_input_tokens:
            raise RequestLimitError("input token preflight limit exceeded")
        if self.reserved_total + self.request_reserve > self.attempt_cap:
            raise RequestLimitError("request reservation exceeds attempt cap")
        index = self.calls_reserved
        self.calls_reserved += 1
        self.reserved_total += self.request_reserve
        self.in_flight += 1
        self.input_bytes_seen.append(prompt_bytes)
        return index, prompt_bytes

    def finish(self, actual_cost: F, input_tokens: int, output_tokens: int) -> tuple[str, ...]:
        money(actual_cost)
        if self.in_flight <= 0:
            raise RequestLimitError("request completion without reservation")
        if type(input_tokens) is not int or type(output_tokens) is not int or min(input_tokens, output_tokens) < 0:
            raise RequestLimitError("invalid provider token usage")
        self.in_flight -= 1
        reasons = []
        if actual_cost > self.request_reserve:
            self.overrun_seen = True
            reasons.append("request_cost_over_reservation")
        if input_tokens > self.max_input_tokens:
            self.limit_violation_seen = True
            reasons.append("reported_input_tokens_over_limit")
        if output_tokens > self.max_output_tokens:
            self.limit_violation_seen = True
            reasons.append("reported_output_tokens_over_limit")
        return tuple(reasons)
