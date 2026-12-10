import sys
import json
from pathlib import Path
from fractions import Fraction as F
from scripts.candidate_runtime import Config,Action,run_task
from scripts.process_runner import ProcessRunner
from scripts.cost_ledger import Ledger

def test_real_upstream_agent_restart_and_independent_verdict(tmp_path):
    a=Config("fixture-cheap","mini-swe-agent@2.4.6")
    b=Config("fixture-strong","mini-swe-agent@2.4.6")
    cmd=(sys.executable,str(Path(__file__).with_name("adapter.py").resolve()))
    # ProcessRunner strips environment; wrapper sets required offline settings before import.
    runner=ProcessRunner(tmp_path/"work",{a:cmd,b:cmd},timeout=30)
    ledger=Ledger(tmp_path/"cost.db")
    try:
        def policy(config,result,cap):
            assert config==a
            # Observable local test, not the independent hidden grader.
            observed=(tmp_path/"work/smoke_0"/result.artifact).read_text()
            return (Action("model",b) if observed=="wrong" else Action("stop"),F(0))
        result=run_task("Create answer.txt","smoke",a,runner,policy,F(1),F(1,4),ledger=ledger)
        assert result.spent==F(1,5) and len(result.events)==2
        assert ledger.totals("smoke")== (F(1,5),F(0),0)
        for i,expected in [(0,"wrong"),(1,"correct")]:
            root=tmp_path/"work"/f"smoke_{i}"
            assert (root/"answer.txt").read_text()==expected
            trajectory=json.loads((root/"trajectory.json").read_text())
            assert trajectory["info"]["mini_version"]=="2.4.6"
            assert trajectory["info"]["model_stats"]["api_calls"]==2
    finally: ledger.close()
