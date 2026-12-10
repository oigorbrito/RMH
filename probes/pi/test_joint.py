import os,sys
from pathlib import Path
from fractions import Fraction as F
from scripts.candidate_runtime import Config,Action,run_task
from scripts.process_runner import ProcessRunner
from scripts.cost_ledger import Ledger

def test_two_actual_harnesses_joint_restart(tmp_path):
    a=Config("fixture-cheap","mini-swe-agent@2.4.6")
    b=Config("fixture-strong","pi@1.8.0")
    base=Path(__file__).resolve().parents[1]
    commands={a:(sys.executable,str(base/"mini/adapter.py")),
              b:(os.environ["RMH_NODE"],str(base/"pi/adapter.mjs"))}
    runner=ProcessRunner(tmp_path/"work",commands,timeout=60)
    ledger=Ledger(tmp_path/"cost.db")
    try:
        result=run_task("Create answer.txt","joint",a,runner,
            lambda *args:(Action("joint",b),F(0)),F(1),F(1,4),ledger=ledger)
        assert result.spent==F(1,5)
        assert (tmp_path/"work/joint_0/answer.txt").read_text()=="wrong"
        assert (tmp_path/"work/joint_1/answer.txt").read_text()=="correct"
        assert result.events[1].kind=="joint"
        assert ledger.totals("joint")== (F(1,5),F(0),0)
    finally: ledger.close()

def test_pi_adapter_direct_diagnostics(tmp_path):
    import json, subprocess
    adapter=Path(__file__).with_name("adapter.mjs").resolve()
    request={"task":"Create answer.txt","execution":"direct:0","model":"fixture-strong","harness":"pi@1.8.0","previous":None,"cap":"1/4"}
    result=subprocess.run([os.environ["RMH_NODE"],str(adapter)],cwd=tmp_path,
        env={"HOME":str(tmp_path),"PATH":"/usr/bin:/bin","LANG":"C.UTF-8"},
        input=json.dumps(request),text=True,capture_output=True,timeout=60)
    assert result.returncode==0, result.stderr[-4000:]
    assert json.loads(result.stdout)["artifact"]=="answer.txt"
    assert (tmp_path/"answer.txt").read_text()=="correct"

