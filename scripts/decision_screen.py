"""Exploratory completed-attempt decision controls on pinned empirical trials.

Cost is observable after settlement, not a mid-run stopping signal.
Never supplies the hidden verdict to a policy. No fitted thresholds.
"""
import json
from fractions import Fraction as F
from pathlib import Path

from scripts.offline_replay import Trial, fixed, pareto
from scripts.policy_eval import Case, Observation, evaluate, money

THRESHOLDS = (F(1,4), F(1), F(2), F(4))

def spend_gate(action, threshold):
    money(threshold)
    return lambda obs, available: action if action in available and obs.spent >= threshold else "stop"

def screen(arms, overhead=F(0)):
    money(overhead)
    if len(arms)<2 or any(set(rows)!=set(next(iter(arms.values()))) for rows in arms.values()):
        raise ValueError("matched arms required")
    results={}
    for a, first in arms.items():
        results[a]=fixed(first)
        for b, second in arms.items():
            if a==b:
                continue
            cases=[Case(k,t,Observation(None,t.cost,False,None),{b:second[k]},overhead)
                   for k,t in sorted(first.items())]
            for limit in (F(0), *THRESHOLDS):
                results[f"{a} -> {b} @ {limit}"]=evaluate(cases,spend_gate(b,limit))
    return results

def main():
    from scripts.offline_replay import index_trials
    path=Path(__file__).resolve().parents[1]/"tests/fixtures/frontier_harness_v1.json"
    data=json.loads(path.read_text())
    arms={k:index_trials((r["task"],Trial(r["success"],F(r["cost"]))) for r in rows)
          for k,rows in data["configurations"].items()}
    results=screen(arms)
    points={k:v.result if hasattr(v,"result") else v for k,v in results.items()}
    print(f"historical exploratory controls: {len(points)}; source {data['source_blob']}")
    for k,r in pareto(points).items():
        e=results[k]
        print(k,r.successes,r.tasks,f"{float(r.cost):.6f}",f"{float(r.cpa):.6f}",
              getattr(e,"tp",None),getattr(e,"fp",None),getattr(e,"recovered",None),getattr(e,"lost",None))
    for k in ("pi-responses -> exo @ 1","codex -> exo @ 1"):
        e=results[k]; r=e.result
        print(k,r.successes,r.tasks,float(r.cpa),e.tp,e.fp,e.fn,e.tn,e.recovered,e.lost)



def jev_screen(data, overhead=F(0)):
    """Replay matched strong-arm harness restarts using completed attempt signals.

    Routed arms are standalone external-execution controls, never a surrogate
    for a known second-attempt trajectory. Terminus excluded (timeout confound).
    """
    from scripts.policy_eval import signal_retry, timeout_restart
    from scripts.offline_replay import index_trials
    groups={}
    for row in data["rows"]:
        key=(row["harness"],row["arm"])
        if row["success"] not in ("0","1"):
            raise ValueError("invalid binary verdict")
        t=Trial(row["success"]=="1",F(row["cost"]))
        # Only execution exceptions, not verifier/infrastructure exceptions.
        obs=Observation(F(row["agent_s"]) if row["agent_s"] else None,t.cost,row["exception"] in
                        ("AgentTimeoutError","NonZeroAgentExitCodeError"),None)
        groups.setdefault(key,[]).append((row["task"],t,obs))
    expected={(h,a) for h in ("dsh","mswe","pi") for a in ("jah-strong","jah-auto-t75")}
    if groups.keys()!=expected:
        raise ValueError("incomplete arm matrix")
    trials={k:index_trials((task,t) for task,t,o in rows) for k,rows in groups.items()}
    if len({frozenset(a) for a in trials.values()})!=1 or len(next(iter(trials.values())))!=74:
        raise ValueError("unmatched task keys")
    out={f"{h}/{a}":fixed(t) for (h,a),t in trials.items()}
    for (h,a),rows in groups.items():
        if a!="jah-strong":
            continue
        for destination in ("dsh","mswe","pi"):
            if h==destination:
                continue
            alternate=trials[destination,a]
            cases=[Case(task,t,o,{destination:alternate[task]},overhead) for task,t,o in rows]
            policies={"always":spend_gate(destination,F(0)),
                      "agent_exception":signal_retry(destination),
                      "elapsed_300s":timeout_restart(destination,F(300)),
                      "elapsed_600s":timeout_restart(destination,F(600)),
                      "spent_1usd":spend_gate(destination,F(1))}
            for name,policy in policies.items():
                out[f"{h}->{destination}/{name}"]=evaluate(cases,policy)
    return out

def report_jev():
    path=Path(__file__).resolve().parents[1]/"tests/fixtures/jev_lite_decision.json"
    data=json.loads(path.read_text())
    results=jev_screen(data)
    points={k:v.result if hasattr(v,"result") else v for k,v in results.items()}
    print("Jev historical controls:",len(points),data["source_blob"])
    for k,r in pareto(points).items():
        print(k,r.successes,r.tasks,float(r.cpa))
    for k,e in results.items():
        if k.endswith("/agent_exception"):
            r=e.result
            print(k,r.successes,float(r.cpa),e.tp,e.fp,e.fn,e.tn,e.recovered,e.lost)

if __name__=="__main__":
    main()
    report_jev()
