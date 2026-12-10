"""Direct tests for pre-operational request limits, ledger reservations and reconciliation.

These run against the real RequestBudget, Ledger and run_task. No provider, network or
credential is involved. Each fail-closed branch is exercised explicitly rather than
inferred from the simulator's happy path.
"""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from fractions import Fraction as F
from pathlib import Path

from scripts.candidate_runtime import Action, Config, Outcome, run_task
from scripts.cost_ledger import Ledger
from scripts.request_limits import RequestBudget, RequestLimitError, input_prompt_bytes

ROOT = Path(__file__).resolve().parents[1]
NODE = os.environ.get("RMH_NODE") or shutil.which("node")
MINI = "mini-swe-agent@2.4.6"


def budget(max_input_tokens=100, max_output_tokens=50, max_calls=2,
           max_concurrency=1, request_reserve=F(1, 10), attempt_cap=F(1, 5)):
    return RequestBudget(max_input_tokens, max_output_tokens, max_calls,
                         max_concurrency, request_reserve, attempt_cap)


def payload(text="hi", max_tokens=50):
    return {"messages": [{"role": "user", "content": text}], "max_tokens": max_tokens}


class RequestBudgetTests(unittest.TestCase):
    def test_construction_rejects_unsafe_configuration(self):
        with self.assertRaises(ValueError):
            budget(max_concurrency=2)
        with self.assertRaises(ValueError):
            budget(max_input_tokens=True)  # bool is not an accepted int limit
        with self.assertRaises(ValueError):
            budget(request_reserve=F(0))
        with self.assertRaises(ValueError):  # attempt cap cannot cover every slot
            budget(attempt_cap=F(1, 20))

    def test_output_limit_must_be_explicit_and_unchanged(self):
        b = budget()
        with self.assertRaisesRegex(RequestLimitError, "output token limit"):
            b.reserve({"messages": []})
        with self.assertRaisesRegex(RequestLimitError, "output token limit"):
            b.reserve(payload(max_tokens=51))
        index, _ = b.reserve({"messages": [], "max_completion_tokens": 50})
        self.assertEqual(index, 0)

    def test_input_preflight_limit_refuses_before_reservation(self):
        b = budget(max_input_tokens=100)
        with self.assertRaisesRegex(RequestLimitError, "input token preflight"):
            b.reserve(payload("x" * 400))
        self.assertEqual(b.calls_reserved, 0)
        self.assertEqual(b.in_flight, 0)

    def test_concurrency_is_one_in_flight_request(self):
        b = budget(max_calls=2)
        b.reserve(payload())
        with self.assertRaisesRegex(RequestLimitError, "concurrency"):
            b.reserve(payload())
        b.finish(F(1, 20), 1, 1)
        b.reserve(payload())  # allowed once the first request has settled

    def test_call_count_per_attempt_is_bounded(self):
        b = budget(max_calls=2)
        for _ in range(2):
            b.reserve(payload())
            b.finish(F(1, 20), 1, 1)
        with self.assertRaisesRegex(RequestLimitError, "maximum provider calls"):
            b.reserve(payload())

    def test_finish_without_reservation_is_refused(self):
        with self.assertRaisesRegex(RequestLimitError, "without reservation"):
            budget().finish(F(0), 0, 0)

    def test_invalid_usage_is_refused_without_releasing_slot(self):
        b = budget()
        b.reserve(payload())
        with self.assertRaisesRegex(RequestLimitError, "invalid provider token usage"):
            b.finish(F(1, 20), -1, 0)
        self.assertEqual(b.in_flight, 1)  # state unchanged: the slot is still pending

    def test_cost_overrun_blocks_every_later_request(self):
        b = budget(max_calls=2)
        b.reserve(payload())
        reasons = b.finish(F(1, 9), 1, 1)
        self.assertEqual(reasons, ("request_cost_over_reservation",))
        with self.assertRaisesRegex(RequestLimitError, "prior per-request reservation overrun"):
            b.reserve(payload())

    def test_reported_output_over_limit_is_recorded(self):
        b = budget()
        b.reserve(payload())
        reasons = b.finish(F(1, 20), 1, 51)
        self.assertIn("reported_output_tokens_over_limit", reasons)
        self.assertTrue(b.limit_violation_seen)

    def test_python_and_node_input_byte_proxies_agree(self):
        if not NODE:
            self.skipTest("node executable not available")
        sample = {"messages": [{"role": "user", "content": "fix ção 🚀 \u0001 \"q\""}],
                  "tools": [{"type": "function", "function": {"name": "write"}}]}
        js = ("const p=JSON.parse(process.argv[1]);"
              "process.stdout.write(String(Buffer.byteLength(JSON.stringify({messages:p.messages,"
              "tools:p.tools??[]}),'utf8')))")
        result = subprocess.run([NODE, "-e", js, json.dumps(sample)], capture_output=True,
                                text=True, timeout=60, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(int(result.stdout), input_prompt_bytes(sample))


class LedgerControlTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.ledger = Ledger(Path(self.tmp.name) / "cost.db")
        self.addCleanup(self.ledger.close)
        self.ledger.start("r", F(1))

    def test_reserve_many_rejects_duplicate_sequence_numbers(self):
        with self.assertRaises(ValueError):
            self.ledger.reserve_many("r", [(0, "provider_request", F(1, 10)),
                                           (0, "provider_request", F(1, 10))])
        self.assertEqual(self.ledger.totals("r"), (F(0), F(0), 0))

    def test_reserve_many_is_all_or_nothing_under_budget(self):
        with self.assertRaisesRegex(RuntimeError, "budget exhausted"):
            self.ledger.reserve_many("r", [(0, "provider_request", F(6, 10)),
                                           (1, "provider_request", F(6, 10))])
        self.assertEqual(self.ledger.totals("r"), (F(0), F(0), 0))

    def test_violation_requires_a_reservation_and_blocks_run(self):
        with self.assertRaisesRegex(RuntimeError, "no reservation"):
            self.ledger.record_violation("r", 7, "request_limit", "1/10", "x")
        self.ledger.reserve("r", 0, "provider_request", F(1, 10))
        self.ledger.settle("r", 0, F(1, 10))
        self.ledger.record_violation("r", 0, "request_limit", "1/10", "reported_input_tokens_over_limit")
        self.assertEqual(self.ledger.violations("r"),
                         [(0, "request_limit", "1/10", "reported_input_tokens_over_limit")])
        with self.assertRaisesRegex(RuntimeError, "permanently blocked"):
            self.ledger.reserve("r", 1, "provider_request", F(1, 100))


def request_usage(*costs, violations=()):
    """Full usage shape required by Outcome; token counts are placeholders for the reconciliation logic."""
    rows = [{"input_tokens": 1, "output_tokens": 1, "cache_read_tokens": 0,
             "cache_write_tokens": 0, "reasoning_tokens": 0, "prompt_tokens_total": 1,
             "tool_calls": 1, "input_payload_bytes": 10, "cost_usd": c,
             "limit_violations": list(violations) if i == 0 else []}
            for i, c in enumerate(costs)]
    total: dict[str, object] = {k: sum(int(r[k]) for r in rows) for k in (
        "input_tokens", "output_tokens", "cache_read_tokens",
        "cache_write_tokens", "reasoning_tokens")}
    total["reported_cost_usd"] = str(sum((F(c) for c in costs), F(0)))
    total["requests"] = rows
    return total


class ReconciliationTests(unittest.TestCase):
    """Simulated billing reconciliation through run_task. Fail-closed on every mismatch."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.ledger = Ledger(Path(self.tmp.name) / "cost.db")
        self.addCleanup(self.ledger.close)

    def run_with(self, run_id, outcome, max_request_calls=2):
        def runner(*_args):
            return outcome
        def stop(*_args):
            return Action("stop"), F(0)
        return run_task("task", run_id, Config("m", MINI), runner, stop, F(1), F(1, 4),
                        ledger=self.ledger, request_cap=F(1, 20),
                        max_request_calls=max_request_calls)

    def test_reconciling_billing_settles_each_slot(self):
        result = self.run_with("ok", Outcome("answer.txt", F(1, 10), "completed",
                                             request_usage("1/20", "1/20")))
        self.assertEqual(result.spent, F(1, 10))
        self.assertEqual(self.ledger.totals("ok"), (F(1, 10), F(0), 0))

    def test_missing_billing_leaves_every_slot_unsettled(self):
        with self.assertRaisesRegex(RuntimeError, "billing details missing; spend unknown"):
            self.run_with("nobill", Outcome("answer.txt", F(1, 10), "completed", None))
        self.assertEqual(self.ledger.totals("nobill")[2], 2)
        with self.assertRaisesRegex(RuntimeError, "reconciliation required"):
            self.ledger.reserve_many("nobill", [(9, "provider_request", F(1, 20))])

    def test_more_requests_than_reserved_slots_is_refused(self):
        with self.assertRaisesRegex(RuntimeError, "billing details missing"):
            self.run_with("extra", Outcome("answer.txt", F(3, 20), "completed",
                                           request_usage("1/20", "1/20", "1/20")))

    def test_inconsistent_billing_is_refused_when_outcome_is_built(self):
        # Outcome validates reported totals against request rows before the run sees them,
        # so an aggregate that does not match its request rows cannot reach settlement.
        with self.assertRaisesRegex(ValueError, "mismatch"):
            Outcome("answer.txt", F(1, 10), "completed", request_usage("1/20"))

    def test_request_limit_violation_is_recorded_and_blocks_run(self):
        with self.assertRaisesRegex(RuntimeError, "permanently blocked"):
            self.run_with("viol", Outcome("answer.txt", F(1, 10), "completed",
                                          request_usage("1/20", "1/20",
                                                        violations=["reported_input_tokens_over_limit"])))
        self.assertEqual(self.ledger.violations("viol")[0][1], "request_limit")
        with self.assertRaisesRegex(RuntimeError, "permanently blocked"):
            self.ledger.reserve_many("viol", [(9, "provider_request", F(1, 100))])


if __name__ == "__main__":
    unittest.main()
