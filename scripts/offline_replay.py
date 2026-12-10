"""Offline matched-trial evaluator. Oracle restart is not a deployable policy."""
from dataclasses import dataclass
from fractions import Fraction
from collections.abc import Mapping

@dataclass(frozen=True)
class Trial:
    success: bool
    cost: Fraction

    def __post_init__(self):
        if type(self.success) is not bool:
            raise ValueError("binary verdict required")
        if type(self.cost) is not Fraction or self.cost < 0:
            raise ValueError("known nonnegative rational cost required")

@dataclass(frozen=True)
class Result:
    tasks: int
    successes: int
    cost: Fraction
    escalations: int = 0

    @property
    def cpa(self):
        return self.cost / self.successes if self.successes else None

def index_trials(rows):
    """Rows are (task, Trial); reject duplicate or empty task identities."""
    result = {}
    for key, trial in rows:
        if not isinstance(key, str) or not key.strip() or key in result:
            raise ValueError("invalid or duplicate task key")
        if not isinstance(trial, Trial):
            raise ValueError("invalid trial")
        result[key] = trial
    if not result:
        raise ValueError("empty trial set")
    return result

def _validate(rows):
    if not isinstance(rows, Mapping):
        raise ValueError("task mapping required")
    return index_trials(rows.items())

def fixed(rows):
    rows = _validate(rows)
    return Result(len(rows), sum(t.success for t in rows.values()),
                  sum((t.cost for t in rows.values()), Fraction(0)))

def oracle_restart(first, second, overhead=Fraction(0)):
    """Charge second independent attempt only on known first failure.
    overhead is total policy cost, not cost per escalation.
    Callers must verify common task version and trial provenance.
    """
    first, second = _validate(first), _validate(second)
    if first.keys() != second.keys():
        raise ValueError("unmatched task keys")
    if type(overhead) is not Fraction or overhead < 0:
        raise ValueError("known nonnegative overhead required")
    base = fixed(first)
    failures = [k for k, t in first.items() if not t.success]
    return Result(base.tasks, base.successes + sum(second[k].success for k in failures),
                  base.cost + overhead + sum((second[k].cost for k in failures), Fraction(0)),
                  len(failures))

def action_kind(first, second):
    """(model identity, harness identity); same pair requires distinct attempts."""
    if any(not isinstance(x, tuple) or len(x) != 2 or
           any(not isinstance(v, str) or not v.strip() for v in x)
           for x in (first, second)):
        raise ValueError("model/harness identity required")
    model, harness = first[0] != second[0], first[1] != second[1]
    return {(False,False):"retry", (True,False):"model",
            (False,True):"harness", (True,True):"joint"}[model,harness]

def pareto(results):
    """CPA/resolution frontier for comparable task counts only."""
    results = dict(results)
    if not results or any(not isinstance(v, Result) for v in results.values()):
        raise ValueError("nonempty result mapping required")
    if len({v.tasks for v in results.values()}) != 1:
        raise ValueError("unmatched task counts")
    return {k:a for k,a in results.items() if a.cpa is not None and not any(
        b.cpa is not None and b.successes >= a.successes and b.cpa <= a.cpa
        and (b.successes > a.successes or b.cpa < a.cpa)
        for b in results.values())}
