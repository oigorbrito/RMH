"""Configured offline cascade entrypoint. Only the bundled fixture adapters are enabled."""
import argparse
import json
import os
import re
import sys
from fractions import Fraction as F
from pathlib import Path

from scripts.candidate_runtime import Action, Config, Verification, run_task
from scripts.cost_ledger import Ledger
from scripts.offline_replay import action_kind
from scripts.process_runner import ProcessRunner

ROOT=Path(__file__).resolve().parents[1]
HARNESSES={"mini-swe-agent@2.4.6":"mini","pi@1.8.0":"pi"}
MODELS={"fixture-cheap","fixture-strong"}

def config_pair(value):
    if not isinstance(value,dict) or set(value)!={"model","harness"}:
        raise ValueError("invalid configuration")
    if value["model"] not in MODELS or value["harness"] not in HARNESSES:
        raise ValueError("only offline fixture configurations enabled")
    return Config(value["model"],value["harness"])

def positive(value):
    if not isinstance(value,str):
        raise ValueError("costs must be rational strings")
    v=F(value)
    if v<=0: raise ValueError("positive cost required")
    return v

def execute(settings, run_id, root, node=None):
    """Exercise existing SDKs with deterministic models and fixture file check."""
    if not isinstance(settings,dict) or set(settings)!={"task","initial","fallback","budget","attempt_cap","verification_cap"}:
        raise ValueError("invalid settings")
    task=settings["task"]
    if task!="Create answer.txt":
        raise ValueError("only the bundled fixture task is supported")
    initial=config_pair(settings["initial"])
    fallback=config_pair(settings["fallback"])
    budget,attempt_cap,verification_cap=(positive(settings[k]) for k in ("budget","attempt_cap","verification_cap"))
    if not isinstance(run_id,str) or not re.fullmatch(r"[A-Za-z0-9_-]+",run_id):
        raise ValueError("invalid run id")
    root=Path(root).resolve()
    root.mkdir(parents=True,exist_ok=True)
    if any(HARNESSES[c.harness]=="pi" for c in (initial,fallback)):
        if not node or not Path(node).is_absolute():
            raise ValueError("absolute Node executable required for Pi")
    cmds={}
    for c in (initial,fallback):
        cmds[c]=(sys.executable,str(ROOT/"probes/mini/adapter.py")) if HARNESSES[c.harness]=="mini" else (node,str(ROOT/"probes/pi/adapter.mjs"))
    runner=ProcessRunner(root/"work",cmds,timeout=60)
    ledger=Ledger(root/"ledger.sqlite")
    def verify(task_id, execution, config, outcome, cap):
        if outcome.artifact!="answer.txt": raise ValueError("unexpected artifact")
        file=root/"work"/execution.replace(":","_")/"answer.txt"
        if file.is_symlink() or not file.is_file(): raise ValueError("missing regular artifact")
        return Verification(file.read_text(encoding="utf-8")=="correct",F(0))
    def policy(config,outcome,verdict,cap):
        if verdict is None or verdict.passed:
            return Action("stop"),F(0)
        return Action(action_kind((config.model,config.harness),(fallback.model,fallback.harness)),fallback),F(0)
    try:
        result=run_task(task,run_id,initial,runner,policy,budget,attempt_cap,ledger=ledger,
                        verifier=verify,verification_cap=verification_cap)
        totals=ledger.totals(run_id)
        return {"run_id":run_id,"reason":result.reason,"spent":str(result.spent),
                "verified":result.events[-1].verification.passed if result.events and result.events[-1].verification is not None else None,
                "attempts":[{"execution":e.execution,"action":e.kind,"model":e.config.model,"harness":e.config.harness,
                             "cost":str(e.outcome.cost),"verified":e.verification.passed if e.verification else None}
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
