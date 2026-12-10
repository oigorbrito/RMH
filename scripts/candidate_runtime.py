"""Single-task offline candidate orchestration; no provider implementation.
A runner must enforce each reserved cap before any billable work.
Unknown costs/errors stop the run; no automatic retry after unknown spend.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from typing import Protocol

from scripts.offline_replay import action_kind
from scripts.policy_eval import money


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
            raise TypeError("invalid artifact handle")
        if self.status not in ("running","completed","failed"):
            raise ValueError("invalid status")
        if self.usage is not None:
            keys={"input_tokens","output_tokens","cache_read_tokens","cache_write_tokens","reasoning_tokens","reported_cost_usd","requests"}
            if not isinstance(self.usage,dict) or set(self.usage)!=keys or not isinstance(self.usage["requests"],list):
                raise ValueError("invalid provider usage")
            counts=("input_tokens","output_tokens","cache_read_tokens","cache_write_tokens","reasoning_tokens")
            if any(type(self.usage[k]) is not int or self.usage[k]<0 for k in counts):
                raise ValueError("invalid provider token usage")
            request_keys={"input_tokens","output_tokens","cache_read_tokens","cache_write_tokens","reasoning_tokens","prompt_tokens_total","tool_calls","input_payload_bytes","cost_usd","limit_violations"}
            request_counts=counts+("prompt_tokens_total","tool_calls","input_payload_bytes")
            for request in self.usage["requests"]:
                if not isinstance(request,dict) or set(request)!=request_keys:
                    raise ValueError("invalid per-request usage")
                if any(type(request[k]) is not int or request[k]<0 for k in request_counts):
                    raise ValueError("invalid per-request usage counts")
                if request["prompt_tokens_total"] != request["input_tokens"]+request["cache_read_tokens"]+request["cache_write_tokens"]:
                    raise ValueError("prompt token categories do not reconcile")
                if not isinstance(request["limit_violations"],list) or any(not isinstance(x,str) or not x for x in request["limit_violations"]):
                    raise ValueError("invalid per-request limit violations")
                money(F(request["cost_usd"]))
            for key in counts:
                if self.usage[key] != sum(request[key] for request in self.usage["requests"]):
                    raise ValueError("aggregate provider token usage mismatch")
            if not isinstance(self.usage["reported_cost_usd"],str):
                raise ValueError("provider-reported cost required")
            reported=F(self.usage["reported_cost_usd"])
            money(reported)
            if reported!=self.cost or sum((F(r["cost_usd"]) for r in self.usage["requests"]),F(0))!=self.cost:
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

def settle_request_reservations(ledger,run_id,base,result,request_cap,max_request_calls):
    requests=result.usage.get("requests") if result.usage is not None else None
    if not isinstance(requests,list) or not requests or len(requests)>max_request_calls:
        raise RuntimeError("provider request billing details missing; spend unknown")
    actual_total=sum((F(row["cost_usd"]) for row in requests),F(0))
    if actual_total!=result.cost:
        raise RuntimeError("provider request costs do not reconcile; spend unknown")
    settlement_error=None
    limit_violation=False
    for index in range(max_request_calls):
        row=requests[index] if index<len(requests) else None
        actual=F(row["cost_usd"]) if row is not None else F(0)
        if ledger is not None:
            try:
                ledger.settle(run_id,base+index,actual)
            except RuntimeError as error:
                if "cap violation" not in str(error):
                    raise
                settlement_error=error
        if row is not None and row["limit_violations"]:
            limit_violation=True
            if ledger is not None:
                ledger.record_violation(run_id,base+index,"request_limit",
                    str(request_cap),"|".join(row["limit_violations"]))
    if settlement_error is not None:
        raise settlement_error
    if limit_violation:
        raise RuntimeError("provider request limit violation; run permanently blocked")


def run_task(task, run_id, initial, runner, policy, budget, attempt_cap,
             max_calls=2, decision_cap=F(0), ledger=None, verifier=None,
             verification_cap=F(0), request_cap=None, max_request_calls=None):
    """Sequential bounded execution; runner may reserve each provider request slot.

    A provider-mode ledger reserves every request slot before launching the SDK
    attempt. Known request costs settle individually; missing details leave all
    slots pending. The ledger is local accounting, never a provider hard cap.
    """
    for x in (budget,attempt_cap,decision_cap,verification_cap):
        money(x)
    request_mode=request_cap is not None or max_request_calls is not None
    if request_mode:
        if request_cap is None or type(max_request_calls) is not int or not 1<=max_request_calls<=100:
            raise ValueError("request cap and bounded request count must be supplied together")
        money(request_cap)
        if request_cap<=0 or request_cap*max_request_calls>attempt_cap:
            raise ValueError("attempt cap does not cover request reservations")
    else:
        max_request_calls=1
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
    reservation_stride=max_request_calls+2
    for i in range(max_calls):
        remaining=budget-spent
        if remaining<attempt_cap:
            return Run(tuple(events),spent,"budget",artifact)
        base=i*reservation_stride
        if ledger is not None:
            if request_mode:
                ledger.reserve_many(run_id,[(base+j,"provider_request",request_cap)
                                            for j in range(max_request_calls)])
            else:
                ledger.reserve(run_id,base,"runner",attempt_cap)
        result=runner(task,execution,config,previous,attempt_cap)
        if not isinstance(result,Outcome):
            raise TypeError("runner must return Outcome; spend unknown")
        if request_mode:
            settle_request_reservations(ledger,run_id,base,result,request_cap,max_request_calls)
        elif ledger is not None:
            ledger.settle(run_id,base,result.cost)
        if result.cost>attempt_cap:
            raise RuntimeError("runner exceeded attempt cap; stop")
        spent+=result.cost
        artifact=result.artifact
        verdict=None
        verifier_seq=base+max_request_calls
        decision_seq=verifier_seq+1
        if verifier is not None and result.status=="completed":
            if budget-spent<verification_cap:
                events.append(Event(kind,execution,config,attempt_cap,result))
                return Run(tuple(events),spent,"verification_budget",artifact)
            if ledger is not None:
                ledger.reserve(run_id,verifier_seq,"verifier",verification_cap)
            verdict=verifier(task,execution,config,result,verification_cap)
            if isinstance(verdict,Verification) and ledger is not None:
                ledger.settle(run_id,verifier_seq,verdict.cost)
            if not isinstance(verdict,Verification) or verdict.cost>verification_cap:
                raise RuntimeError("verifier violated cost/verdict contract; stop")
            spent+=verdict.cost
        events.append(Event(kind,execution,config,attempt_cap,result,verdict))
        if i+1==max_calls:
            return Run(tuple(events),spent,"call_limit",artifact)
        if budget-spent<decision_cap:
            return Run(tuple(events),spent,"budget",artifact)
        if ledger is not None:
            ledger.reserve(run_id,decision_seq,"decision",decision_cap)
        action,fee=(policy(config,result,verdict,decision_cap) if verifier is not None
                    else policy(config,result,decision_cap))
        money(fee)
        if ledger is not None:
            ledger.settle(run_id,decision_seq,fee)
        if fee>decision_cap or not isinstance(action,Action):
            raise RuntimeError("policy violated cost/action contract; stop")
        spent+=fee
        if action.kind=="stop":
            return Run(tuple(events),spent,"policy_stop",artifact)
        if action.target is None:
            raise ValueError("non-stop action requires target")
        if action.kind=="continue":
            if action.target!=config or result.status!="running":
                raise ValueError("continue requires live same-config state")
            previous=artifact
        else:
            if action.kind!=action_kind((config.model,config.harness),
                                        (action.target.model,action.target.harness)):
                raise ValueError("action does not match target")
            execution=f"{run_id}:{i+1}"
            previous=None
        config=action.target
        kind=action.kind
    raise AssertionError("unreachable")
