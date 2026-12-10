"""Paired repeated-trial historical replay; no training or provider calls."""
import itertools
import json
import random
from fractions import Fraction as F
from pathlib import Path

from scripts.offline_replay import Trial, action_kind, fixed, oracle_restart, pareto
from scripts.policy_eval import (
    Case,
    Observation,
    choose_action,
    evaluate,
    signal_retry,
    timeout_restart,
)

SYNTHETIC_ESTIMATE_SOURCE="illustrative fixed estimates for code-path screening; not empirical recovery probabilities"
SYNTHETIC_ESTIMATES={
    "retry":(F(1,10),F(1,10)),
    "model":(F(1,2),F(1,5)),
    "harness":(F(2,5),F(3,20)),
    "joint":(F(3,5),F(1,4)),
}

def adaptive_evaluation(source,arms,combos,first):
    target_ids={str(config):config for config in arms}
    cases=[]
    for task,first_run,second_run in combos:
        row=first[task,first_run]
        trial=Trial(row["success"],F(row["cost"]))
        alternatives={str(config):Trial(trials[task,second_run]["success"],F(trials[task,second_run]["cost"]))
                      for config,trials in arms.items()}
        observation=Observation(F(row["elapsed"]) if row["elapsed"] is not None else None,
                                trial.cost,row["error"],None)
        cases.append(Case(str((task,first_run,second_run)),trial,observation,alternatives))
    def policy(observation,available):
        if not observation.error:
            return "stop"
        estimates={candidate:SYNTHETIC_ESTIMATES[action_kind(source,target_ids[candidate])]
                   for candidate in available}
        return choose_action(estimates,F(1))
    return evaluate(cases,policy)

def screen(data, complete=True):
    """Use all six ordered distinct run-label pairs per task, not 60 independent tasks."""
    arms={}
    checksum={}
    versions={}
    for raw in data["rows"]:
        if len(raw)!=len(data["fields"]):
            raise ValueError("invalid row width")
        row=dict(zip(data["fields"],raw,strict=True))
        if row["coverage"] not in ("complete","partial","recovered"):
            raise ValueError("invalid cost coverage")
        if type(row["run"]) is not int or row["run"] not in (1,2,3):
            raise ValueError("invalid run label")
        if not row["checksum"] or not row["task"] or not row["version"]:
            raise ValueError("missing provenance")
        Trial(row["success"],F(row["cost"]))
        task=row["task"]
        if checksum.setdefault(task,row["checksum"])!=row["checksum"]:
            raise ValueError("task checksum mismatch")
        arm=(row["model"],row["harness"])
        if versions.setdefault(arm,row["version"])!=row["version"]:
            raise ValueError("version mismatch")
        key=(task,row["run"])
        table=arms.setdefault(arm,{})
        if key in table:
            raise ValueError("duplicate trial")
        table[key]=row
    tasks=sorted(checksum)
    keys={(task,r) for task in tasks for r in (1,2,3)}
    arms={a:v for a,v in arms.items() if set(v)==keys}
    if complete:
        arms={a:v for a,v in arms.items() if all(r["coverage"] in ("complete","recovered") for r in v.values())}
    if not arms:
        raise ValueError("no eligible arms")
    combos=[(t,i,j) for t in tasks for i,j in itertools.permutations((1,2,3),2)]
    results={}
    detail={}
    for a,first in arms.items():
        def trial(x):
            return Trial(x["success"],F(x["cost"]))
        x={str((t,i,j)):trial(first[t,i]) for t,i,j in combos}
        results[("fixed",a,a,"fixed")]=fixed(x)
        for b,second in arms.items():
            kind=action_kind(a,b)
            y={str((t,i,j)):trial(second[t,j]) for t,i,j in combos}
            results[(kind,a,b,"oracle")]=oracle_restart(x,y)
            cases=[]
            for t,i,j in combos:
                row=first[t,i]
                key=str((t,i,j))
                cases.append(Case(key,x[key],Observation(F(row["elapsed"]) if row["elapsed"] is not None else None,
                    x[key].cost,row["error"],None),{"restart":y[key]}))
            for name,p in (("exception",signal_retry("restart")),("elapsed900",timeout_restart("restart",F(900))),
                           ("always",lambda *_:"restart")):
                e=evaluate(cases,p)
                k=(kind,a,b,name)
                results[k]=e.result
                detail[k]=e
        adaptive_key=("adaptive",a,"all","synthetic-estimates")
        adaptive=adaptive_evaluation(a,arms,combos,first)
        results[adaptive_key]=adaptive.result
        detail[adaptive_key]=adaptive
    return results,detail

def paired_bootstrap(data, x, y, draws=2000, seed=20261210):
    """Descriptive paired task-cluster percentile intervals (not selection-adjusted)."""
    task_index=data["fields"].index("task")
    tasks=sorted({r[task_index] for r in data["rows"]})
    per_task=[]
    for task in tasks:
        sub={**data,"rows":[r for r in data["rows"] if r[task_index]==task]}
        selected,_=screen(sub)
        per_task.append((selected[x],selected[y]))
    rng=random.Random(seed)
    differences=[]
    for _ in range(draws):
        sample=rng.choices(per_task,k=len(tasks))
        sx=sum(a.successes for a,b in sample)
        sy=sum(b.successes for a,b in sample)
        cx=sum(float(a.cost) for a,b in sample)
        cy=sum(float(b.cost) for a,b in sample)
        differences.append(((sx-sy)/(6*len(tasks)),cx/sx-cy/sy if sx and sy else None))
    def interval(values):
        values=sorted(v for v in values if v is not None)
        if not values:
            return None
        return values[int(.025*(len(values)-1))],values[int(.975*(len(values)-1))]
    return tuple(interval([p[i] for p in differences]) for i in (0,1))

def main():
    path=Path(__file__).resolve().parents[1]/"tests/fixtures/harnessmark_repeat.json"
    data=json.loads(path.read_text())
    for complete in (True,False):
        results,details=screen(data,complete)
        print("complete coverage only",complete,"strategies",len(results))
        for mode in ("oracle","observed"):
            selected={k:v for k,v in results.items() if k[-1]=="fixed" or (k[-1]=="oracle")== (mode=="oracle")}
            print(mode)
            seen=set()
            for k,v in sorted(pareto(selected).items(), key=lambda kv:(kv[1].successes,kv[0][0]!="fixed")):
                point=(v.successes,v.cpa)
                if point in seen:
                    continue
                seen.add(point)
                print(k,v.successes,v.tasks,round(float(v.cpa),6),v.escalations)
        for kind in ("fixed","retry","model","harness","joint"):
            pool={k:v for k,v in results.items() if k[0]==kind and k[-1] in ("fixed","oracle")}
            print(kind,"best CPA", min(((float(v.cpa),k,v.successes) for k,v in pool.items() if v.cpa is not None)))
        print("adaptive provenance:",SYNTHETIC_ESTIMATE_SOURCE)
        for key,entry in sorted(details.items(),key=lambda item:str(item[0])):
            if key[0]!="adaptive":
                continue
            row=entry.result
            cpa="undefined" if row.cpa is None else f"{float(row.cpa):.6f}"
            print("adaptive",key[1],"resolution",f"{row.successes}/{row.tasks}",
                  "cost",f"{float(row.cost):.6f}","CPA",cpa,"interventions",row.escalations,
                  "recoveries",entry.recovered,"false_interventions",entry.fp,
                  "omitted_interventions",entry.fn,"lost_successes",entry.lost,
                  "decision_cost",f"{float(entry.decision_cost):.6f}")
    pi=("deepseek-v4p1-flash","pi")
    opencode=("deepseek-v4p1-flash","opencode-v2")
    print("retry OpenCode minus switch Pi->OpenCode bootstrap",paired_bootstrap(data,
          ("retry",opencode,opencode,"oracle"),("harness",pi,opencode,"oracle")))
if __name__=="__main__":
    main()
