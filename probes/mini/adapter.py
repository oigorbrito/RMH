"""mini-SWE-agent 2.4.6 adapter: fixtures or OpenRouter simulation to numeric loopback only."""
import argparse
import importlib
import json
import os
import sys
import tempfile
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path
from typing import Any

# Windows stores os.environ keys in upper case; compare case-insensitively so SystemRoot survives.
_SAFE_ENV={"PATH","HOME","LANG","COMSPEC","SYSTEMROOT","TEMP","TMP","USERPROFILE"}
for _name in tuple(os.environ):
    if _name.upper() not in _SAFE_ENV:
        os.environ.pop(_name,None)
_MINI_CONFIG_DIR=tempfile.TemporaryDirectory(prefix="rmh-mini-config-")
os.environ["MSWEA_SILENT_STARTUP"]="1"
os.environ["MSWEA_GLOBAL_CONFIG_DIR"]=_MINI_CONFIG_DIR.name
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))


def _mini(module: str, name: str | None = None) -> Any:
    """Lazily load the lock-pinned mini-SWE-agent (requirements/mini.lock).

    Loaded at call time so checkers on the global interpreter do not need the package.
    """
    loaded=importlib.import_module(module)
    return getattr(loaded,name) if name else loaded


def load_minisweagent():
    version=_mini("minisweagent").__version__
    DefaultAgent=_mini("minisweagent.agents.default","DefaultAgent")
    LocalEnvironment=_mini("minisweagent.environments.local","LocalEnvironment")
    test_models="minisweagent.models.test_models"
    DeterministicModel=_mini(test_models,"DeterministicModel")
    make_output=_mini(test_models,"make_output")
    return version,DefaultAgent,LocalEnvironment,DeterministicModel,make_output


def parse_args():
    parser=argparse.ArgumentParser()
    parser.add_argument("--openrouter-simulator")
    parser.add_argument("--upstream")
    return parser.parse_args()


def usage_from_response(response,input_payload_bytes,limits,budget):
    row=response.get("usage")
    if not isinstance(row,dict) or row.get("is_byok") is not False:
        raise RuntimeError("provider-reported usage missing; spend unknown")
    def count(value):
        if type(value) is not int or value<0:
            raise RuntimeError("provider token usage missing or invalid; spend unknown")
        return value
    prompt=count(row.get("prompt_tokens"))
    completion=count(row.get("completion_tokens"))
    prompt_details=row.get("prompt_tokens_details")
    completion_details=row.get("completion_tokens_details")
    prompt_details=prompt_details if isinstance(prompt_details,dict) else {}
    completion_details=completion_details if isinstance(completion_details,dict) else {}
    cache_read=count(prompt_details.get("cached_tokens",0))
    cache_write=count(prompt_details.get("cache_write_tokens",0))
    reasoning=count(completion_details.get("reasoning_tokens",0))
    raw_cost=row.get("cost")
    if not isinstance(raw_cost,(int,float)) or isinstance(raw_cost,bool):
        raise TypeError("provider cost must be numeric")
    cost=Decimal(str(raw_cost))
    if cost<=0:
        raise RuntimeError("provider-reported cost missing; spend unknown")
    calls=response.get("choices",[{}])[0].get("message",{}).get("tool_calls") or []
    reasons=list(budget.finish(F(cost),prompt,completion))
    if reasoning>completion:
        reasons.append("reasoning_tokens_exceed_completion_tokens")
    return {"input_tokens":prompt-cache_read-cache_write,"output_tokens":completion,
        "cache_read_tokens":cache_read,"cache_write_tokens":cache_write,
        "reasoning_tokens":reasoning,"prompt_tokens_total":prompt,
        "tool_calls":len(calls),"input_payload_bytes":input_payload_bytes,
        "cost_usd":str(F(cost)),"limit_violations":reasons}


def aggregate_usage(requests):
    fields=("input_tokens","output_tokens","cache_read_tokens","cache_write_tokens","reasoning_tokens")
    aggregate: dict[str,Any]={key:sum(call[key] for call in requests) for key in fields}
    aggregate["reported_cost_usd"]=str(sum((F(call["cost_usd"]) for call in requests),F(0)))
    aggregate["requests"]=requests
    return aggregate


def run_fixture(request):
    _,DefaultAgent,LocalEnvironment,DeterministicModel,make_output=load_minisweagent()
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
    from scripts.request_limits import RequestBudget, RequestLimitError
    _,DefaultAgent,LocalEnvironment,_,_=load_minisweagent()
    OpenRouterModel=_mini("minisweagent.models.openrouter_model","OpenRouterModel")
    BASH_TOOL=_mini("minisweagent.models.utils.actions_toolcall","BASH_TOOL")
    profile=model_profile(request["model"])
    if upstream!=profile["upstream"]:
        raise ValueError("simulator upstream does not match approved profile")
    endpoint=simulator_url(base_url)+"/chat/completions"
    if request["harness"]!="mini-swe-agent@2.4.6" or request["previous"] is not None:
        raise ValueError("OpenRouter simulation supports clean mini-SWE runs only")
    limits=request.get("request_limits")
    if not isinstance(limits,dict):
        raise TypeError("explicit request limits required")
    request_reserve=F(limits["request_reserve_usd"])
    attempt_cap=F(request["cap"])
    budget=RequestBudget(limits["max_input_tokens_per_call"],limits["max_output_tokens_per_call"],
        limits["max_calls_per_attempt"],limits["max_concurrency"],request_reserve,attempt_cap)
    os.environ["OPENROUTER_API_KEY"]="rmh-local-simulator-no-secret"
    os.environ["MSWEA_MODEL_RETRY_STOP_AFTER_ATTEMPT"]="1"
    model_kwargs={"provider":provider_routing(upstream),"max_tokens":limits["max_output_tokens_per_call"]}
    model=OpenRouterModel(model_name=profile["canonical_slug"],model_kwargs=model_kwargs,
        max_consecutive_format_errors=1)
    model._api_url=endpoint
    original_query=model._query
    requests=[]
    def guarded_query(messages,**kwargs):
        payload={"model":model.config.model_name,"messages":messages,"tools":[BASH_TOOL],
            "usage":{"include":True},**(model.config.model_kwargs|kwargs)}
        _call_index,input_bytes=budget.reserve(payload)
        response=original_query(messages,**kwargs)
        requests.append(usage_from_response(response,input_bytes,limits,budget))
        return response
    model._query=guarded_query
    model.abort_exceptions.append(RequestLimitError)
    agent=DefaultAgent(model,LocalEnvironment(cwd=str(Path.cwd()),timeout=5),
        system_template="Simulator integration test",instance_template="{{task}}",
        step_limit=limits["max_calls_per_attempt"],cost_limit=float(attempt_cap),
        wall_time_limit_seconds=limits["timeout_seconds"],max_consecutive_format_errors=1,
        output_path=Path("trajectory.json"))
    result=agent.run(request["task"])
    if result["exit_status"]!="Submitted" or agent.n_calls!=len(requests) or not requests:
        raise RuntimeError("unexpected OpenRouter simulator agent result")
    usage=aggregate_usage(requests)
    cost=F(usage["reported_cost_usd"])
    return {"artifact":"answer.txt","cost":str(cost),"status":"completed","usage":usage}


def main():
    if load_minisweagent()[0]!="2.4.6":
        raise RuntimeError("unexpected upstream version")
    args=parse_args()
    try:
        request=json.load(sys.stdin)
    except json.JSONDecodeError as error:
        raise ValueError("invalid request JSON; spend unknown") from error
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
