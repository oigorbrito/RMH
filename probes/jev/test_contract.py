"""Historical upstream interface probe; not current model compatibility or quality."""
import asyncio
import math

import pytest
from jevagentharness.config import RouterCfg
from jevagentharness.decision import Decision, DecisionBackend, RulesBackend, JevBackend
from jevagentharness.router import Router, Session, QUESTION, session_key
from jevagentharness.types import Message, Request

class Fixed(DecisionBackend):
    def __init__(self, p):
        self.p = p
        self.calls = 0
    async def decide(self, state, q):
        self.calls += 1
        return Decision(p=self.p, model="mock", cost_usd=0.001)

class CheckedBackend(DecisionBackend):
    """Probe-only boundary: invalid distributions fail into upstream strong fallback."""
    def __init__(self, inner):
        self.inner = inner
    async def decide(self, state, q):
        d = await self.inner.decide(state, q)
        if (set(d.p) != set(q.options) or
            any(not math.isfinite(v) or v < 0 or v > 1 for v in d.p.values()) or
            not math.isclose(sum(d.p.values()), 1, abs_tol=1e-9) or
            not math.isfinite(d.cost_usd) or d.cost_usd < 0):
            raise ValueError("invalid decision")
        return d

def request(session=None):
    return Request(messages=[Message.of("user","fix task"),
                             Message.of("assistant","read"),
                             Message.of("tool","ERROR")], session=session)

def test_rules_and_explicit_session():
    a,b=request("execution-a"),request("execution-b")
    assert session_key(a) != session_key(b)
    # Document why explicit execution identity is mandatory.
    assert session_key(request()) == session_key(request())
    r=Router(RouterCfg(), RulesBackend())
    assert asyncio.run(r.route(Session("execution-a"),a))["tier"] == "strong"

@pytest.mark.parametrize("prob,tier", [(.2,"fast"),(.8,"strong")])
def test_route_and_retry_idempotence(prob,tier):
    b=Fixed({"hard":prob,"routine":1-prob})
    r=Router(RouterCfg(),CheckedBackend(b))
    s=Session("execution-a")
    async def run():
        one=await r.route(s,request("execution-a"))
        two=await r.route(s,request("execution-a"))
        assert one["tier"] == two["tier"] == tier
        assert b.calls == 1
        assert one["decision"]["cost_usd"] == .001
    asyncio.run(run())

@pytest.mark.parametrize("p",[{"hard":float("nan"),"routine":.5},
                              {"hard":-.1,"routine":1.1},
                              {"hard":.2},
                              {"hard":.2,"routine":.2}])
def test_bad_decision_fails_strong(p):
    r=Router(RouterCfg(),CheckedBackend(Fixed(p)))
    result=asyncio.run(r.route(Session("a"),request("a")))
    assert result["tier"] == "strong"
    assert result["reason"] == "decision_error"

def test_raw_upstream_parser_gap():
    # Characterization: pinned upstream accepts a negative probability.
    d=JevBackend(provider="local")._parse(
        {"answers":{"next_step":{"probabilities":{"hard":-.1,"routine":1.1}}}},
        QUESTION,0)
    assert d.p["hard"] < 0
