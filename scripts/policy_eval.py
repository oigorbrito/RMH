"""Provider-free decision-policy evaluation. No oracle labels are exposed to policy."""
from dataclasses import dataclass
from fractions import Fraction as F

from scripts.offline_replay import Result, Trial


def money(x):
    if type(x) is not F or x < 0:
        raise ValueError("known nonnegative rational cost required")
    return x

@dataclass(frozen=True)
class Observation:
    """Signals available at the decision point; never hidden grading labels."""
    elapsed: F | None
    spent: F
    error: bool
    test_passed: bool | None
    def __post_init__(self):
        if self.elapsed is not None:
            money(self.elapsed)
        money(self.spent)
        if type(self.error) is not bool or (self.test_passed is not None and type(self.test_passed) is not bool):
            raise ValueError("invalid observable signal")

@dataclass(frozen=True)
class Case:
    task: str
    first: Trial
    observation: Observation
    alternatives: dict
    decision_cost: F = F(0)
    def __post_init__(self):
        if not isinstance(self.task,str) or not self.task.strip():
            raise ValueError("missing task identity")
        if not isinstance(self.first,Trial) or not isinstance(self.observation,Observation):
            raise TypeError("invalid first trial")
        if self.observation.spent != self.first.cost:
            raise ValueError("only completed-attempt restart supported")
        if not isinstance(self.alternatives,dict) or any(
            not isinstance(k,str) or not k or k=="stop" or not isinstance(v,Trial)
            for k,v in self.alternatives.items()):
            raise ValueError("invalid alternative")
        money(self.decision_cost)

@dataclass(frozen=True)
class Evaluation:
    result: Result
    tp: int
    fp: int
    fn: int
    tn: int
    recovered: int
    lost: int
    decision_cost: F

def evaluate(cases, policy):
    """Policy receives only observation and available action IDs.
    Replacement semantics: a second attempt replaces the first outcome.
    Costs include all attempts and per-task decision cost.
    """
    cases=list(cases)
    if not cases or any(not isinstance(c,Case) for c in cases):
        raise ValueError("nonempty cases required")
    if len({c.task for c in cases}) != len(cases):
        raise ValueError("duplicate task")
    successes=escalations=tp=fp=fn=tn=recovered=lost=0
    cost=F(0)
    decision_cost=F(0)
    for c in cases:
        action=policy(c.observation,tuple(sorted(c.alternatives)))
        if action!="stop" and action not in c.alternatives:
            raise ValueError("unknown policy action")
        cost+=c.first.cost+c.decision_cost
        decision_cost+=c.decision_cost
        if action=="stop":
            successes+=c.first.success
            if c.first.success:
                tn+=1
            else:
                fn+=1
        else:
            second=c.alternatives[action]
            escalations+=1
            cost+=second.cost
            successes+=second.success
            if c.first.success:
                fp+=1
                lost+=not second.success
            else:
                tp+=1
                recovered+=second.success
    return Evaluation(Result(len(cases),successes,cost,escalations),tp,fp,fn,tn,recovered,lost,decision_cost)

def signal_retry(action):
    return lambda obs,available: action if action in available and (obs.error or obs.test_passed is False) else "stop"

def timeout_restart(action, threshold):
    money(threshold)
    # Completed-attempt elapsed signal, not mid-run timeout or saved prefix cost.
    return lambda obs,available: action if action in available and obs.elapsed is not None and obs.elapsed>=threshold else "stop"

def expected_incremental_value(delta_success, incremental_cost, value_per_success):
    """Expected net value in dollars; delta may be negative from lost successes."""
    if type(delta_success) is not F or not -1 <= delta_success <= 1:
        raise ValueError("invalid expected success delta")
    money(incremental_cost)
    money(value_per_success)
    return delta_success*value_per_success-incremental_cost

def choose_action(estimates, value_per_success):
    """Select best positive net value from externally supplied estimates.
    No training, no estimated probability claims; tie chooses lexical action.
    """
    money(value_per_success)
    scores=[]
    for action,(delta,cost) in estimates.items():
        if not isinstance(action,str) or not action or action=="stop":
            raise ValueError("invalid action")
        scores.append((expected_incremental_value(delta,cost,value_per_success),action))
    good=sorted(((-v,k) for v,k in scores if v>0))
    return good[0][1] if good else "stop"
