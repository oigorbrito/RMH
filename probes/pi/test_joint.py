import json
import os
import subprocess
import sys
from fractions import Fraction as F
from pathlib import Path

import pytest

from scripts.candidate_runtime import Action, Config, Verification, run_task
from scripts.cost_ledger import Ledger
from scripts.process_runner import ProcessRunner

HARNESSES=("mini-swe-agent@2.4.6","pi@1.9.0")
MODELS=("fixture-cheap","fixture-strong")

def fixture_environment(home,project=None):
    env={"HOME":str(home),"PATH":"/usr/bin:/bin","LANG":"C.UTF-8"}
    if project is not None:
        env["PYTHONPATH"]=str(project)
    if os.name=="nt":
        for name in ("COMSPEC","SystemRoot"):
            value=os.environ.get(name)
            if value:
                env[name]=value
    return env

@pytest.mark.parametrize("harness",HARNESSES)
@pytest.mark.parametrize("action",("stop","retry","model","harness","joint"))
def test_actual_harness_restart_matrix(tmp_path,harness,action):
    a=Config(MODELS[0],harness)
    b=None if action=="stop" else Config(
        MODELS[1] if action in ("model","joint") else MODELS[0],
        next(h for h in HARNESSES if h!=harness) if action in ("harness","joint") else harness)
    base=Path(__file__).resolve().parents[1]
    commands={Config(m,h):((sys.executable,str(base/"mini/adapter.py")) if h==HARNESSES[0]
              else (os.environ["RMH_NODE"],str(base/"pi/adapter.mjs")))
              for h in HARNESSES for m in MODELS}
    runner=ProcessRunner(tmp_path/"work",commands,timeout=60)
    ledger=Ledger(tmp_path/"cost.db")
    try:
        result=run_task("Create answer.txt","matrix",a,runner,
            lambda *args:(Action(action,b),F(0)),F(1),F(1,4),ledger=ledger)
        n=1 if action=="stop" else 2
        assert len(result.events)==n
        assert result.spent==F(n,10)
        assert (tmp_path/"work/matrix_0/answer.txt").read_text()=="wrong"
        assert (tmp_path/"work/matrix_0/trajectory.json").is_file()
        if n==2:
            assert b is not None
            assert result.events[1].kind==action
            assert result.events[1].config==b
            assert result.events[1].execution=="matrix:1"
            assert (tmp_path/"work/matrix_1/answer.txt").read_text()==(
                "correct" if b.model==MODELS[1] else "wrong")
            assert (tmp_path/"work/matrix_1/trajectory.json").is_file()
        else:
            assert not (tmp_path/"work/matrix_1").exists()
        assert ledger.totals("matrix")== (F(n,10),F(0),0)
    finally:
        ledger.close()

def test_pi_adapter_direct_diagnostics(tmp_path):
    adapter=Path(__file__).with_name("adapter.mjs").resolve()
    request={"task":"Create answer.txt","execution":"direct:0","model":"fixture-strong","harness":"pi@1.9.0","previous":None,"cap":"1/4"}
    result=subprocess.run([os.environ["RMH_NODE"],str(adapter)],cwd=tmp_path,
        env=fixture_environment(tmp_path),
        input=json.dumps(request),text=True,capture_output=True,timeout=60,check=False)
    assert result.returncode==0, result.stderr[-4000:]
    assert json.loads(result.stdout)["artifact"]=="answer.txt"
    assert (tmp_path/"answer.txt").read_text()=="correct"


def test_pi_native_session_resume(tmp_path):
    """Resume a real persisted Pi session at a completed turn, across processes."""
    a=Config(MODELS[0],HARNESSES[1])
    commands={a:(os.environ["RMH_NODE"],str(Path(__file__).with_name("adapter.mjs").resolve()))}
    runner=ProcessRunner(tmp_path/"work",commands,timeout=60)
    ledger=Ledger(tmp_path/"cost.db")
    try:
        result=run_task("Continuation fixture","resume",a,runner,
            lambda *args:(Action("continue",a),F(0)),F(1),F(1,4),ledger=ledger)
        assert [e.execution for e in result.events]==["resume:0","resume:0"]
        assert result.events[0].outcome.status=="running"
        assert result.events[1].outcome.status=="completed"
        workspace=tmp_path/"work/resume_0"
        assert (workspace/"answer.txt").read_text()=="correct"
        import json
        msgs=json.loads((workspace/"trajectory.json").read_text())
        assert sum(m["role"]=="user" for m in msgs)==2
        assert ledger.totals("resume")== (F(1,5),F(0),0)
        assert len(list((tmp_path/"work").iterdir()))==1
    finally:
        ledger.close()

@pytest.mark.parametrize("initial_model",[MODELS[0],MODELS[1]])
def test_verified_conditional_joint_cascade(tmp_path,initial_model):
    first=Config(initial_model,HARNESSES[0])
    second=Config(MODELS[1],HARNESSES[1])
    base=Path(__file__).resolve().parents[1]
    commands={first:(sys.executable,str(base/"mini/adapter.py")),
              second:(os.environ["RMH_NODE"],str(base/"pi/adapter.mjs"))}
    runner=ProcessRunner(tmp_path/"work",commands,timeout=60)
    ledger=Ledger(tmp_path/"cost.db")
    calls=[]
    def verifier(task,execution,config,outcome,cap):
        # Fixture-only independent check of produced file; no model-provided verdict.
        assert outcome.artifact=="answer.txt"
        path=tmp_path/"work"/execution.replace(":","_")/"answer.txt"
        calls.append(execution)
        return Verification(path.read_text()=="correct",F(1,100))
    def policy(config,outcome,verdict,cap):
        return (Action("stop") if verdict.passed else Action("joint",second),F(0))
    try:
        r=run_task("Create answer.txt","verified",first,runner,policy,F(1),F(1,4),
                   ledger=ledger,verifier=verifier,verification_cap=F(1,100))
        count=1 if initial_model==MODELS[1] else 2
        assert len(r.events)==count
        assert len(calls)==count
        assert r.events[-1].verification.passed
        assert r.spent==F(11*count,100)
        assert ledger.totals("verified")== (r.spent,F(0),0)
        if count==2:
            assert not r.events[0].verification.passed
            assert r.events[1].kind=="joint"
    finally:
        ledger.close()

@pytest.mark.parametrize("initial_model",MODELS)
def test_mvp_configured_cli_end_to_end(tmp_path,initial_model):
    settings={"task":"Create answer.txt",
      "initial":{"model":initial_model,"harness":HARNESSES[0]},
      "fallback":{"model":MODELS[1],"harness":HARNESSES[1]},
      "budget":"1","attempt_cap":"1/4","verification_cap":"1/100"}
    conf=tmp_path/"config.json"
    conf.write_text(json.dumps(settings))
    project=Path(__file__).resolve().parents[2]
    result=subprocess.run([sys.executable,"-m","scripts.mvp","--config",str(conf),
      "--run-id","demo","--work-dir",str(tmp_path/"mvp"),"--node",os.environ["RMH_NODE"]],
      cwd=project,env=fixture_environment(tmp_path,project),text=True,capture_output=True,
      timeout=120,check=False)
    assert result.returncode==0,result.stderr[-4000:]
    data=json.loads(result.stdout)
    assert data["verified"] is True
    count=2 if initial_model==MODELS[0] else 1
    assert len(data["attempts"])==count
    assert data["spent"]==str(F(count,10))
    assert data["ledger"]=={"settled":str(F(count,10)),"unsettled":"0","pending":0}
    if count==2:
        assert data["attempts"][0]["verified"] is False
        assert data["attempts"][1]["action"]=="joint"
