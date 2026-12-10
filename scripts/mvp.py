"""Offline cascade entrypoint: fixtures plus an explicitly loopback-only provider simulator."""
import argparse
import json
import re
import sys
from fractions import Fraction as F
from pathlib import Path

from scripts.candidate_runtime import Action, Config, Verification, run_task
from scripts.cost_ledger import Ledger
from scripts.offline_replay import action_kind
from scripts.openrouter_config import (
    PROFILES,
    SIMULATOR_MODE,
    model_profile,
    simulator_url,
)
from scripts.policy_eval import choose_action
from scripts.process_runner import ProcessRunner

ROOT=Path(__file__).resolve().parents[1]
HARNESSES={"mini-swe-agent@2.4.6":"mini","pi@1.9.0":"pi"}
MODELS={"fixture-cheap","fixture-strong"}

def config_pair(value, simulator_enabled=False):
    if not isinstance(value,dict) or set(value)!={"model","harness"}:
        raise ValueError("invalid configuration")
    model=value["model"]
    allowed=(model in PROFILES if simulator_enabled else model in MODELS)
    if not allowed or value["harness"] not in HARNESSES:
        raise ValueError("only offline fixtures or approved loopback simulator profiles enabled")
    return Config(model,value["harness"])

def parse_request_limits(value):
    fields={"max_input_tokens_per_call","max_output_tokens_per_call","max_calls_per_attempt",
            "max_attempts_per_task","max_concurrency","request_reserve_usd","timeout_seconds"}
    if not isinstance(value,dict) or set(value)!=fields:
        raise ValueError("explicit request limits required for simulator mode")
    limits=dict(value)
    bounds={"max_input_tokens_per_call":(128,65536),"max_output_tokens_per_call":(1,4096),
            "max_calls_per_attempt":(1,16),"max_attempts_per_task":(1,8),"max_concurrency":(1,1),
            "timeout_seconds":(1,300)}
    for key,(minimum,maximum) in bounds.items():
        if type(limits[key]) is not int or not minimum<=limits[key]<=maximum:
            raise ValueError(f"invalid {key}")
    limits["request_reserve_usd"]=str(positive(limits["request_reserve_usd"]))
    return limits


def positive(value):
    if not isinstance(value,str):
        raise TypeError("costs must be rational strings")
    v=F(value)
    if v<=0:
        raise ValueError("positive cost required")
    return v

def nonnegative(value):
    if not isinstance(value,str):
        raise TypeError("costs must be rational strings")
    v=F(value)
    if v<0:
        raise ValueError("nonnegative cost required")
    return v

def alternative(value, simulator_enabled=False):
    if not isinstance(value,dict) or set(value)-{"id","model","harness","transition"} or not {"id","model","harness"}<=set(value):
        raise ValueError("invalid alternative")
    if not isinstance(value["id"],str) or not value["id"].strip():
        raise ValueError("alternative id required")
    transition=value.get("transition")
    if transition is not None and transition not in ("continue","retry","model","harness","joint"):
        raise ValueError("invalid alternative transition")
    target=config_pair({"model":value["model"],"harness":value["harness"]},simulator_enabled)
    return value["id"],target,transition

def parse_estimate(key,row,alternatives):
    if key not in alternatives or not isinstance(row,dict) or set(row)!={"delta_success","incremental_cost","provenance"}:
        raise ValueError("estimate must reference a configured alternative")
    if not isinstance(row["delta_success"],str) or not isinstance(row["incremental_cost"],str):
        raise TypeError("estimates must use rational strings")
    delta=F(row["delta_success"])
    if not -1<=delta<=1:
        raise ValueError("expected success delta must be between -1 and 1")
    cost=nonnegative(row["incremental_cost"])
    provenance=row["provenance"]
    classes=("synthetic","replay","operational")
    if not isinstance(provenance,dict) or set(provenance)!={"class","source"}:
        raise ValueError("explicit estimate provenance required")
    if provenance["class"] not in classes or not isinstance(provenance["source"],str) or not provenance["source"].strip():
        raise ValueError("explicit estimate provenance required")
    return delta,cost,provenance

def economic_candidates(config,outcome,verification,alternatives,estimates):
    available={}
    for key,(target,requested) in alternatives.items():
        if key not in estimates:
            continue
        if outcome.status=="running":
            if verification is None and requested=="continue" and target==config:
                available[key]=("continue",target)
            continue
        if outcome.status!="completed" or verification is None or verification.passed or requested=="continue":
            continue
        kind="retry" if target==config else action_kind((config.model,config.harness),(target.model,target.harness))
        if requested is None or requested==kind:
            available[key]=(kind,target)
    return available

def build_economic_policy(alternatives,specification):
    """Build fail-closed action selection from externally supplied estimates.

    Estimates are conditional on a failed independent verification. They are
    not inferred from benchmark labels or fixture outcomes; missing estimates
    mean stop. Each estimate must state its evidence class and source.
    """
    fields={"mode","value_per_success","estimates","decision_fee"}
    if not isinstance(specification,dict) or set(specification)!=fields:
        raise ValueError("invalid economic policy")
    if specification["mode"]!="economic":
        raise ValueError("unsupported policy mode")
    value=nonnegative(specification["value_per_success"])
    fee=nonnegative(specification["decision_fee"])
    rows=specification["estimates"]
    if not isinstance(rows,dict):
        raise TypeError("policy estimates must be an object")
    parsed={key:parse_estimate(key,row,alternatives) for key,row in rows.items()}
    normalized={key:(item if isinstance(item,tuple) else (item,None)) for key,item in alternatives.items()}
    def policy(config,outcome,verification=None,cap=None):
        if cap is None:
            verification=None
        available=economic_candidates(config,outcome,verification,normalized,parsed)
        scores={key:(parsed[key][0],parsed[key][1]+fee) for key in available}
        choice=choose_action(scores,value)
        if choice=="stop":
            return Action("stop"),fee
        kind,target=available[choice]
        return Action(kind,target),fee
    return policy,parsed,fee

def execute(settings, run_id, root, node=None):
    """Run fixture adapters or original SDKs against an explicitly loopback-only simulator."""
    required={"task","initial","fallback","budget","attempt_cap","verification_cap"}
    optional={"alternatives","economic_policy","provider_simulation","execution_limits"}
    if not isinstance(settings,dict) or not required<=set(settings) or set(settings)-required-optional:
        raise ValueError("invalid settings")
    task=settings["task"]
    if task!="Create answer.txt":
        raise ValueError("only the bundled fixture task is supported")
    simulation=settings.get("provider_simulation")
    if simulation is not None:
        if (not isinstance(simulation,dict) or set(simulation)!={"mode","base_url"}
                or simulation["mode"]!=SIMULATOR_MODE):
            raise ValueError("invalid provider simulation")
        base_url=simulator_url(simulation["base_url"])
        request_limits=parse_request_limits(settings.get("execution_limits"))
    else:
        if "execution_limits" in settings:
            raise ValueError("request limits require simulator mode")
        base_url=None
        request_limits=None
    initial=config_pair(settings["initial"],simulator_enabled=base_url is not None)
    fallback=config_pair(settings["fallback"],simulator_enabled=base_url is not None)
    budget,attempt_cap,verification_cap=(positive(settings[k]) for k in ("budget","attempt_cap","verification_cap"))
    if request_limits is not None and F(request_limits["request_reserve_usd"])*request_limits["max_calls_per_attempt"]>attempt_cap:
        raise ValueError("attempt cap does not cover every configured request reservation")
    alternatives: dict[str,tuple[Config,str|None]]={"fallback":(fallback,None)}
    for entry in settings.get("alternatives",[]):
        key,target,transition=alternative(entry,simulator_enabled=base_url is not None)
        if key in alternatives:
            raise ValueError("duplicate alternative id")
        if transition=="continue":
            raise ValueError("fixture adapters support clean restart only")
        alternatives[key]=(target,transition)
    policy_spec=settings.get("economic_policy")
    economic=None
    if policy_spec is not None:
        economic=build_economic_policy(alternatives,policy_spec)
    if not isinstance(run_id,str) or not re.fullmatch(r"[A-Za-z0-9_-]+",run_id):
        raise ValueError("invalid run id")
    root=Path(root).resolve()
    root.mkdir(parents=True,exist_ok=True)
    if any(HARNESSES[c.harness]=="pi" for c in (initial,*(target for target,_ in alternatives.values()))) and (not node or not Path(node).is_absolute()):
        raise ValueError("absolute Node executable required for Pi")
    cmds={}
    for c in {initial,*(target for target,_ in alternatives.values())}:
        if HARNESSES[c.harness]=="mini":
            command=(sys.executable,str(ROOT/"probes/mini/adapter.py"))
        else:
            command=(node,str(ROOT/"probes/pi/adapter.mjs"))
        if base_url is not None:
            profile=model_profile(c.model)
            command+= ("--openrouter-simulator",base_url,"--upstream",profile["upstream"])
        cmds[c]=command
    runner=ProcessRunner(root/"work",cmds,
        timeout=request_limits["timeout_seconds"] if request_limits is not None else 60,
        request_limits=request_limits)
    ledger=Ledger(root/"ledger.sqlite")
    def verify(task_id, execution, config, outcome, cap):
        if outcome.artifact!="answer.txt":
            raise ValueError("unexpected artifact")
        file=root/"work"/execution.replace(":","_")/"answer.txt"
        if file.is_symlink() or not file.is_file():
            raise ValueError("missing regular artifact")
        return Verification(file.read_text(encoding="utf-8")=="correct",F(0))
    if economic is None:
        def fixed_policy(config,outcome,verification,cap):
            if verification is None or verification.passed:
                return Action("stop"),F(0)
            return Action(action_kind((config.model,config.harness),(fallback.model,fallback.harness)),fallback),F(0)
        selected_policy=fixed_policy
        decision_cap=F(0)
    else:
        selected_policy,_,decision_cap=economic
    try:
        result=run_task(task,run_id,initial,runner,selected_policy,budget,attempt_cap,
                        max_calls=request_limits["max_attempts_per_task"] if request_limits is not None else 2,
                        ledger=ledger,verifier=verify,verification_cap=verification_cap,
                        decision_cap=decision_cap,
                        request_cap=F(request_limits["request_reserve_usd"]) if request_limits is not None else None,
                        max_request_calls=request_limits["max_calls_per_attempt"] if request_limits is not None else None)
        totals=ledger.totals(run_id)
        return {"run_id":run_id,"reason":result.reason,"spent":str(result.spent),
                "provider_mode":SIMULATOR_MODE if base_url is not None else "fixtures",
                "policy":"economic" if economic is not None else "fixed_fallback",
                "estimate_classes":sorted({row[2]["class"] for row in economic[1].values()}) if economic is not None else [],
                "estimates":[{"alternative":key,"delta_success":str(row[0]),
                              "incremental_cost":str(row[1]),"provenance":row[2]}
                             for key,row in sorted(economic[1].items())] if economic is not None else [],
                "verified":result.events[-1].verification.passed if result.events and result.events[-1].verification is not None else None,
                "attempts":[{"execution":e.execution,"action":e.kind,"model":e.config.model,
                             "model_snapshot":model_profile(e.config.model)["canonical_slug"] if base_url is not None else None,
                             "harness":e.config.harness,"cost":str(e.outcome.cost),"usage":e.outcome.usage,
                             "verified":e.verification.passed if e.verification else None}
                            for e in result.events],
                "ledger":{"settled":str(totals[0]),"unsettled":str(totals[1]),"pending":totals[2]}}
    finally:
        ledger.close()

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config",required=True)
    ap.add_argument("--run-id",required=True)
    ap.add_argument("--work-dir",required=True)
    ap.add_argument("--node",default=None)
    args=ap.parse_args()
    try:
        settings=json.loads(Path(args.config).read_text(encoding="utf-8"))
        result=execute(settings,args.run_id,args.work_dir,args.node)
        print(json.dumps(result,indent=2))
    except (ValueError,OSError,RuntimeError,ZeroDivisionError) as exc:
        print(f"RMH: {exc}",file=sys.stderr)
        return 1
    return 0 if result["verified"] is True else 2
if __name__=="__main__":
    raise SystemExit(main())
