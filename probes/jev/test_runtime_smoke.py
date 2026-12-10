"""Compose actual pinned Jev rule router with RMH orchestration and ledger.
Agent output remains simulated; no provider or coding-agent integration claim.
"""
import asyncio
from fractions import Fraction as F
from jevagentharness.config import RouterCfg
from jevagentharness.decision import RulesBackend
from jevagentharness.router import Router,Session
from jevagentharness.types import Message,Request
from scripts.candidate_runtime import Config,Outcome,Action,run_task
from scripts.cost_ledger import Ledger

def test_upstream_decision_to_runtime_and_persistent_cost(tmp_path):
    initial=Config("fast","mock-agent")
    strong=Config("strong","mock-agent")
    calls=[]
    router=Router(RouterCfg(),RulesBackend())
    def runner(task,execution,config,previous,cap):
        calls.append((execution,config,previous))
        return Outcome("error" if config==initial else "fixed",F(1,10),"completed")
    def policy(config,outcome,cap):
        req=Request(messages=[Message.of("user","fix task"),Message.of("assistant","test"),
                              Message.of("tool","ERROR" if outcome.artifact=="error" else "ok")],
                    session="smoke:0")
        route=asyncio.run(router.route(Session("smoke:0"),req))
        assert route["tier"]=="strong" and route["reason"]=="hard"
        assert route["decision"]["cost_usd"]==0
        return Action("model",strong),F(0)
    ledger=Ledger(tmp_path/"ledger.db")
    try:
        result=run_task("fix task","smoke",initial,runner,policy,F(1),F(1,4),ledger=ledger)
        assert calls==[("smoke:0",initial,None),("smoke:1",strong,None)]
        assert result.artifact=="fixed" and result.spent==F(1,5)
        assert ledger.totals("smoke")== (F(1,5),F(0),0)
    finally: ledger.close()
