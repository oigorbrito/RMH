"""mini-SWE-agent 2.4.6 adapter: fixtures or OpenRouter simulation to numeric loopback only."""
import argparse
import json
import os
import sys
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path

os.environ["MSWEA_SILENT_STARTUP"]="1"
os.environ["MSWEA_GLOBAL_CONFIG_DIR"]=str(Path.cwd()/".mini-config")
from minisweagent import __version__
from minisweagent.agents.default import DefaultAgent
from minisweagent.environments.local import LocalEnvironment
from minisweagent.models.test_models import DeterministicModel, make_output

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))


def parse_args():
    parser=argparse.ArgumentParser()
    parser.add_argument("--openrouter-simulator")
    parser.add_argument("--upstream")
    return parser.parse_args()


def usage_from_messages(messages,reported_cost):
    rows=[m.get("extra",{}).get("response",{}).get("usage") for m in messages
          if m.get("role")=="assistant" and isinstance(m.get("extra",{}).get("response"),dict)]
    rows=[row for row in rows if isinstance(row,dict)]
    if not rows or any(not isinstance(row.get("cost"),(int,float)) or row["cost"]<=0 or row.get("is_byok") is not False for row in rows):
        raise RuntimeError("provider-reported usage missing; spend unknown")
    def count(value):
        return value if type(value) is int and value>=0 else 0
    def details(row,key):
        value=row.get(key)
        return value if isinstance(value,dict) else {}
    cost=sum((Decimal(str(row["cost"])) for row in rows),Decimal(0))
    if F(cost)!=reported_cost:
        raise RuntimeError("provider-reported cost mismatch")
    return {
        "input_tokens":sum(max(0,count(row.get("prompt_tokens"))-count(details(row,"prompt_tokens_details").get("cached_tokens"))-count(details(row,"prompt_tokens_details").get("cache_write_tokens"))) for row in rows),
        "output_tokens":sum(count(row.get("completion_tokens")) for row in rows),
        "cache_read_tokens":sum(count(details(row,"prompt_tokens_details").get("cached_tokens")) for row in rows),
        "cache_write_tokens":sum(count(details(row,"prompt_tokens_details").get("cache_write_tokens")) for row in rows),
        "reasoning_tokens":sum(count(details(row,"completion_tokens_details").get("reasoning_tokens")) for row in rows),
        "reported_cost_usd":str(F(cost)),
    }


def run_fixture(request):
    if request["model"] not in ("fixture-cheap","fixture-strong"):
        raise ValueError("offline fixture models only")
    cost=F(1,10)
    if F(request["cap"])<cost:
        raise ValueError("insufficient cap")
    answer="wrong" if request["model"]=="fixture-cheap" else "correct"
    write_command=(f'echo|set /p="{answer}" > answer.txt' if os.name=="nt"
                   else f"printf '%s' {answer} > answer.txt")
    commands=[write_command,"echo COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT"]
    outputs=[make_output("scripted",[{"command":command}],cost=.05) for command in commands]
    agent=DefaultAgent(DeterministicModel(outputs=outputs,cost_per_call=.05),
        LocalEnvironment(cwd=str(Path.cwd()),timeout=5),system_template="Offline fixture",
        instance_template="{{task}}",step_limit=2,cost_limit=.1,
        wall_time_limit_seconds=10,output_path=Path("trajectory.json"))
    result=agent.run(request["task"])
    if result["exit_status"]!="Submitted" or agent.n_calls!=2 or abs(agent.cost-.1)>1e-9:
        raise RuntimeError("unexpected upstream execution")
    return {"artifact":"answer.txt","cost":str(cost),"status":"completed"}


def run_openrouter(request,base_url,upstream):
    from scripts.openrouter_config import model_profile, provider_routing, simulator_url
    profile=model_profile(request["model"])
    if upstream!=profile["upstream"]:
        raise ValueError("simulator upstream does not match approved profile")
    endpoint=simulator_url(base_url)+"/chat/completions"
    if request["harness"]!="mini-swe-agent@2.4.6" or request["previous"] is not None:
        raise ValueError("OpenRouter simulation supports clean mini-SWE runs only")
    os.environ["OPENROUTER_API_KEY"]="rmh-local-simulator-no-secret"
    os.environ["MSWEA_MODEL_RETRY_STOP_AFTER_ATTEMPT"]="1"
    from minisweagent.models.openrouter_model import OpenRouterModel
    # mini-SWE-agent's native OpenRouter model has a fixed public URL; redirect only
    # this adapter instance to an explicitly validated numeric loopback simulator.
    model=OpenRouterModel(model_name=profile["canonical_slug"],
        model_kwargs={"provider":provider_routing(upstream)},max_consecutive_format_errors=1)
    model._api_url=endpoint
    agent=DefaultAgent(model,LocalEnvironment(cwd=str(Path.cwd()),timeout=5),
        system_template="Simulator integration test",instance_template="{{task}}",
        step_limit=3,cost_limit=float(F(request["cap"])),wall_time_limit_seconds=30,
        max_consecutive_format_errors=1,output_path=Path("trajectory.json"))
    result=agent.run(request["task"])
    if result["exit_status"]!="Submitted" or agent.n_calls!=2:
        raise RuntimeError("unexpected OpenRouter simulator agent result")
    cost=F(Decimal(str(agent.cost)))
    usage=usage_from_messages(agent.messages,cost)
    if cost>F(request["cap"]):
        raise RuntimeError("provider cost exceeded reserved cap")
    return {"artifact":"answer.txt","cost":str(cost),"status":"completed","usage":usage}


def main():
    if __version__!="2.4.6":
        raise RuntimeError("unexpected upstream version")
    args=parse_args()
    request=json.load(sys.stdin)
    if request["harness"]!="mini-swe-agent@2.4.6" or request["previous"] is not None:
        raise ValueError("clean restart only")
    if args.openrouter_simulator:
        result=run_openrouter(request,args.openrouter_simulator,args.upstream)
    else:
        if args.upstream is not None:
            raise ValueError("upstream requires OpenRouter simulator mode")
        result=run_fixture(request)
    print(json.dumps(result))


if __name__=="__main__":
    main()
