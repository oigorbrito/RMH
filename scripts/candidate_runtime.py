"""Single-task offline candidate orchestration; no provider implementation.
A runner must enforce each reserved cap before any billable work.
Unknown costs/errors stop the run; no automatic retry after unknown spend.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from typing import Protocol
from scripts.policy_eval import money
from scripts.offline_replay import action_kind

@dataclass(frozen=True)
class Config:
    model: str
    harness: str
    def __post_init__(self):
        action_kind((self.model,self.harness),(self.model,self.harness))

@dataclass(frozen=True)
class Outcome:
    artifact: str
    cost: F
    status: str
    usage: dict | None = None
    def __post_init__(self):
        money(self.cost)
        if not isinstance(self.artifact,str):
            raise ValueError("invalid artifact handle")
        if self.status not in ("running","completed","failed"):
            raise ValueError("invalid status")
        if self.usage is not None:
            keys={"input_tokens","output_tokens","cache_read_tokens","cache_write_tokens","reasoning_tokens","reported_cost_usd"}
            if not isinstance(self.usage,dict) or set(self.usage)!=keys:
                raise ValueError("invalid provider usage")
            counts=("input_tokens","output_tokens","cache_read_tokens","cache_write_tokens","reasoning_tokens")
            if any(type(self.usage[k]) is not int or self.usage[k]<0 for k in counts):
                raise ValueError("invalid provider token usage")
            if not isinstance(self.usage["reported_cost_usd"],str):
                raise ValueError("provider-reported cost required")
            reported=F(self.usage["reported_cost_usd"])
            money(reported)
            if reported!=self.cost:
                raise ValueError("provider usage cost mismatch")

@dataclass(frozen=True)
class Action:
    kind: str
    target: Config | None = None
    def __post_init__(self):
        if self.kind not in ("stop","continue","retry","model","harness","joint"):
            raise ValueError("unknown action")
        if (self.kind=="stop") != (self.target is None):
            raise ValueError("target required except stop")
        if self.target is not None and not isinstance(self.target,Config):
            raise ValueError("invalid target")

class Runner(Protocol):
    def __call__(self, task: str, execution: str, config: Config,
                 previous: str | None, cap: F) -> Outcome: ...

@dataclass(frozen=True)
class Verification:
    passed: bool
    cost: F
    def __post_init__(self):
        if type(self.passed) is not bool:
            raise ValueError("binary independent verdict required")
        money(self.cost)

@dataclass(frozen=True)
class Event:
    kind: str
    execution: str
    config: Config
    reserved: F
    outcome: Outcome
    verification: Verification | None = None

@dataclass(frozen=True)
class Run:
    events: tuple[Event,...]
    spent: F
    reason: str
    artifact: str

def run_task(task, run_id, initial, runner, policy, budget, attempt_cap,
             max_calls=2, decision_cap=F(0), ledger=None, verifier=None, verification_cap=F(0)):
    """Sequential bounded execution. Each policy returns (Action, actual cost).
    Optional verifier runs on each completed attempt, including the last.
    When supplied, policy receives (config, outcome, verification_or_none, cap).
    Verifier failures or unknown spend leave the ledger reservation unsettled.
    Verifier, runner and policy must enforce their caps; no provider cap is implied.
    No network, no global budget.
    """
    for x in (budget,attempt_cap,decision_cap,verification_cap): money(x)
    if not isinstance(task,str) or not task.strip() or not isinstance(run_id,str) or not run_id.strip():
        raise ValueError("explicit task and run identity required")
    if not isinstance(initial,Config) or type(max_calls) is not int or max_calls<1 or attempt_cap<=0:
        raise ValueError("invalid execution configuration")
    if ledger is not None:
        ledger.start(run_id,budget)
    spent=F(0)
    events=[]
    config=initial
    kind="initial"
    artifact=""
    previous=None
    execution=f"{run_id}:0"
    for i in range(max_calls):
        remaining=budget-spent
        if remaining<attempt_cap:
            return Run(tuple(events),spent,"budget",artifact)
        # Reserve whole call cap, not expected cost; no partial-call overspend.
        if ledger is not None:
            ledger.reserve(run_id,3*i,"runner",attempt_cap)
        result=runner(task,execution,config,previous,attempt_cap)
        if isinstance(result,Outcome) and ledger is not None:
            ledger.settle(run_id,3*i,result.cost)
        if not isinstance(result,Outcome) or result.cost>attempt_cap:
            raise RuntimeError("runner violated cost/outcome contract; stop")
        spent+=result.cost
        artifact=result.artifact
        verdict=None
        if verifier is not None and result.status=="completed":
            if budget-spent<verification_cap:
                events.append(Event(kind,execution,config,attempt_cap,result))
                return Run(tuple(events),spent,"verification_budget",artifact)
            if ledger is not None:
                ledger.reserve(run_id,3*i+1,"verifier",verification_cap)
            verdict=verifier(task,execution,config,result,verification_cap)
            if isinstance(verdict,Verification) and ledger is not None:
                ledger.settle(run_id,3*i+1,verdict.cost)
            if not isinstance(verdict,Verification) or verdict.cost>verification_cap:
                raise RuntimeError("verifier violated cost/verdict contract; stop")
            spent+=verdict.cost
        events.append(Event(kind,execution,config,attempt_cap,result,verdict))
        if i+1==max_calls:
            return Run(tuple(events),spent,"call_limit",artifact)
        if budget-spent<decision_cap:
            return Run(tuple(events),spent,"budget",artifact)
        if ledger is not None:
            ledger.reserve(run_id,3*i+2,"decision",decision_cap)
        action,fee=(policy(config,result,verdict,decision_cap) if verifier is not None
                    else policy(config,result,decision_cap))
        money(fee)
        if ledger is not None:
            ledger.settle(run_id,3*i+2,fee)
        if fee>decision_cap or not isinstance(action,Action):
            raise RuntimeError("policy violated cost/action contract; stop")
        spent+=fee
        if action.kind=="stop":
            return Run(tuple(events),spent,"policy_stop",artifact)
        if action.kind=="continue":
            if action.target!=config or result.status!="running":
                raise ValueError("continue requires live same-config state")
            previous=artifact
        else:
            if action.kind!=action_kind((config.model,config.harness),
                                        (action.target.model,action.target.harness)):
                raise ValueError("action does not match target")
            # Every restart starts clean: no cross-harness session migration.
            execution=f"{run_id}:{i+1}"
            previous=None
        config=action.target
        kind=action.kind
    raise AssertionError("unreachable")
