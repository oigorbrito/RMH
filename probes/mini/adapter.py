"""Offline SDK adapter for published mini-SWE-agent 2.4.6.
Uses the upstream real agent loop, local environment and deterministic test model.
Never accepts arbitrary model-supplied commands or provider credentials.
"""
import json
import sys
import os
os.environ['MSWEA_SILENT_STARTUP']='1'
os.environ['MSWEA_GLOBAL_CONFIG_DIR']=str(__import__('pathlib').Path.cwd()/'.mini-config')
from pathlib import Path
from fractions import Fraction as F
from minisweagent import __version__
from minisweagent.agents.default import DefaultAgent
from minisweagent.environments.local import LocalEnvironment
from minisweagent.models.test_models import DeterministicModel,make_output

def main():
    if __version__!="2.4.6":
        raise RuntimeError("unexpected upstream version")
    request=json.load(sys.stdin)
    if request["harness"]!="mini-swe-agent@2.4.6" or request["previous"] is not None:
        raise ValueError("clean restart only")
    if request["model"] not in ("fixture-cheap","fixture-strong"):
        raise ValueError("offline fixture models only")
    cost=F(1,10)
    if F(request["cap"])<cost:
        raise ValueError("insufficient cap")
    # Independent test in parent checks the file, not the agent submission.
    answer="wrong" if request["model"]=="fixture-cheap" else "correct"
    write_command=(f'echo|set /p="{answer}" > answer.txt' if os.name=="nt"
                   else f"printf '%s' {answer} > answer.txt")
    commands=[write_command,"echo COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT"]
    outputs=[make_output("scripted", [{"command":c}],cost=.05) for c in commands]
    agent=DefaultAgent(DeterministicModel(outputs=outputs,cost_per_call=.05),
                       LocalEnvironment(cwd=str(Path.cwd()),timeout=5),
                       system_template="Offline fixture",instance_template="{{task}}",
                       step_limit=2,cost_limit=.1,wall_time_limit_seconds=10,
                       output_path=Path("trajectory.json"))
    result=agent.run(request["task"])
    if result["exit_status"]!="Submitted" or agent.n_calls!=2 or abs(agent.cost-.1)>1e-9:
        raise RuntimeError("unexpected upstream execution")
    print(json.dumps({"artifact":"answer.txt","cost":str(cost),"status":"completed"}))

if __name__=="__main__":
    main()
