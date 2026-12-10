"""Original-SDK integration against a local OpenRouter-compatible HTTP simulator.
No real provider, credentials, model inference, or external network is used.
"""
import json
import os
import shutil
import sys
import tempfile
import threading
import time
import unittest
from fractions import Fraction as F
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from scripts.candidate_runtime import Config, run_task
from scripts.cost_ledger import Ledger
from scripts.mvp import execute
from scripts.openrouter_config import PROFILES, provider_routing, simulator_url
from scripts.process_runner import ProcessRunner

ROOT=Path(__file__).resolve().parents[1]
MINI="mini-swe-agent@2.4.6"
PI="pi@1.9.0"
NODE=os.environ.get("RMH_NODE") or shutil.which("node")
DUMMY_AUTH="Bearer rmh-local-simulator-no-secret"


def usage(cost="0.000001"):
    return {"prompt_tokens":120,"completion_tokens":14,
        "prompt_tokens_details":{"cached_tokens":10,"cache_write_tokens":2},
        "completion_tokens_details":{"reasoning_tokens":4},"cost":float(cost),"is_byok":False}


def chat_response(model,tool_call=None,text=None,include_usage=True,incomplete=False,cost="0.000001"):
    message={"role":"assistant","content":text}
    if tool_call is not None:
        message["content"]=None
        message["tool_calls"]=[{"id":"call-rmh","type":"function","function":{
            "name":tool_call[0],"arguments":json.dumps(tool_call[1])}}]
    result={"id":"sim-response","object":"chat.completion","created":1796913234,
        "model":model,"choices":[{"index":0,"message":message,
        "finish_reason":"length" if incomplete else "tool_calls" if tool_call else "stop"}]}
    if include_usage:
        result["usage"]=usage(cost)
    return {"status":200,"json":result}


def sse_response(model,tool_call=None,text=None,include_usage=True,incomplete=False,cost="0.000001"):
    rows=[]
    def chunk(choice,model_id=model):
        return {"id":"sim-stream","object":"chat.completion.chunk","created":1796913234,
                "model":model_id,"choices":[choice]}
    if tool_call is not None:
        name,args=tool_call
        encoded=json.dumps(args)
        split=max(1,len(encoded)//2)
        rows.append(chunk({"index":0,"delta":{"role":"assistant","tool_calls":[
            {"index":0,"id":"call-rmh","type":"function","function":{"name":name,"arguments":encoded[:split]}}]},"finish_reason":None}))
        rows.append(chunk({"index":0,"delta":{"tool_calls":[
            {"index":0,"function":{"arguments":encoded[split:]}}]},"finish_reason":None}))
        rows.append(chunk({"index":0,"delta":{},"finish_reason":"tool_calls"}))
    elif text is not None:
        rows.append(chunk({"index":0,"delta":{"role":"assistant","content":text},"finish_reason":None}))
        if not incomplete:
            rows.append(chunk({"index":0,"delta":{},"finish_reason":"stop"}))
    if include_usage:
        rows.append({"id":"sim-stream","object":"chat.completion.chunk","created":1796913234,
            "model":model,"choices":[],"usage":usage(cost)})
    body="".join("data: "+json.dumps(row)+"\n\n" for row in rows)
    if incomplete:
        body+="data: [DONE]\n\n"
    else:
        body+="data: [DONE]\n\n"
    return {"status":200,"sse":body}


def sse_error_response(model,code=429,message="Rate limit exceeded"):
    frame={"id":"sim-stream-error","object":"chat.completion.chunk","created":1796913234,
        "model":model,"error":{"code":code,"message":message},
        "choices":[{"index":0,"delta":{"content":""},"finish_reason":"error"}]}
    body="data: "+json.dumps(frame)+"\n\ndata: [DONE]\n\n"
    return {"status":200,"sse":body}


def sse_partial_failure_response(model):
    partial={"id":"sim-stream-partial","object":"chat.completion.chunk","created":1796913234,
        "model":model,"choices":[{"index":0,"delta":{"role":"assistant","content":"partial"},"finish_reason":None}]}
    error={"id":"sim-stream-partial","object":"chat.completion.chunk","created":1796913234,
        "model":model,"error":{"code":503,"message":"simulated stream interruption"},
        "choices":[{"index":0,"delta":{},"finish_reason":"error"}]}
    return {"status":200,"sse":"data: "+json.dumps(partial)+"\n\ndata: "+json.dumps(error)+"\n\ndata: [DONE]\n\n"}


def request_limits(**overrides):
    value={"max_input_tokens_per_call":8192,"max_output_tokens_per_call":128,
        "max_calls_per_attempt":4,"max_attempts_per_task":2,"max_concurrency":1,
        "request_reserve_usd":"1/10000","timeout_seconds":60}
    value.update(overrides)
    return value


class OpenRouterSimulator:
    def __init__(self,responses,delay_seconds=0,bind_host="127.0.0.1",advertise_host=None):
        self.responses=list(responses)
        self.delay_seconds=delay_seconds
        self.requests=[]
        self.responses_completed=0
        self.response_completed=threading.Event()
        owner=self
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format, *args):
                del format, args
            def do_POST(self):
                size=int(self.headers.get("Content-Length","0"))
                raw=self.rfile.read(size)
                try:
                    payload=json.loads(raw)
                except json.JSONDecodeError:
                    payload={"invalid_json":raw.decode("utf-8","replace")}
                owner.requests.append({"path":self.path,"body":payload,
                    "authorization":self.headers.get("Authorization"),
                    "remote":self.client_address[0]})
                if owner.delay_seconds:
                    time.sleep(owner.delay_seconds)
                response=owner.responses.pop(0) if owner.responses else {"status":500,"json":{"error":{"message":"unexpected extra request"}}}
                status=response.get("status",200)
                try:
                    self.send_response(status)
                    owner.responses_completed+=1
                    owner.response_completed.set()
                    if payload.get("stream") is True and "sse" in response:
                        content=response["sse"].encode()
                        self.send_header("Content-Type","text/event-stream")
                    else:
                        content=json.dumps(response.get("json",{"error":{"message":"simulated"}})).encode()
                        self.send_header("Content-Type","application/json")
                    self.send_header("Content-Length",str(len(content)))
                    self.end_headers()
                    self.wfile.write(content)
                    self.wfile.flush()
                except (BrokenPipeError,ConnectionResetError):
                    pass
        self.httpd=ThreadingHTTPServer((bind_host,0),Handler)
        self.httpd.daemon_threads=True
        self.thread=threading.Thread(target=self.httpd.serve_forever,daemon=True)
        self.thread.start()
        public_host=advertise_host or bind_host
        self.base_url=f"http://{public_host}:{self.httpd.server_port}/api/v1"
    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.thread.join(timeout=2)
    def __enter__(self): return self
    def __exit__(self,*_args): self.close()


def actions_for(model,harness,costs=("0.000001","0.000001")):
    if harness==MINI:
        if os.name=="nt":
            command='echo|set /p="correct" > answer.txt'
        else:
            command="printf '%s' correct > answer.txt"
        final="echo COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT"
        return [chat_response(model,("bash",{"command":command}),cost=costs[0]),
                chat_response(model,("bash",{"command":final}),cost=costs[1])]
    return [sse_response(model,("write",{"path":"answer.txt","content":"correct"}),cost=costs[0]),
            sse_response(model,text="Task complete",cost=costs[1])]


def child_env(root):
    env={"HOME":str(root),"PATH":"/usr/bin:/bin","LANG":"C.UTF-8"}
    if os.name=="nt":
        for name in ("COMSPEC","SystemRoot"):
            if name in os.environ:
                env[name]=os.environ[name]
    return env


class OpenRouterSimulatorTests(unittest.TestCase):
    def test_only_numeric_loopback_url_and_known_profiles_are_accepted(self):
        self.assertEqual(simulator_url("http://127.0.0.1:12345/api/v1"),"http://127.0.0.1:12345/api/v1")
        for url in ("https://openrouter.ai/api/v1","http://localhost:12345/api/v1",
                    "http://192.0.2.1:12345/api/v1","http://127.0.0.1:12345/api/v1?x=1",
                    "http://user@127.0.0.1:12345/api/v1"):
            with self.subTest(url=url),self.assertRaises(ValueError):
                simulator_url(url)
        self.assertEqual(set(PROFILES),{"upstage/solar-mini-4-5","openai/gpt-6.2-astra"})
        self.assertEqual(provider_routing("Upstage"),{"order":["Upstage"],"only":["Upstage"],
            "allow_fallbacks":False,"require_parameters":True,"data_collection":"deny"})

    @unittest.skipUnless(NODE and Path(NODE).is_absolute(),"absolute Node executable required")
    def test_runtime_executes_original_sdk_simulation_for_each_model_and_harness(self):
        for model in PROFILES:
            for harness in (MINI,PI):
                with self.subTest(model=model,harness=harness),OpenRouterSimulator(actions_for(PROFILES[model]["canonical_slug"],harness)) as sim, tempfile.TemporaryDirectory() as tmp:
                    settings={"task":"Create answer.txt","initial":{"model":model,"harness":harness},
                        "fallback":{"model":model,"harness":harness},"budget":"1/100",
                        "attempt_cap":"1/1000","verification_cap":"1/10000",
                        "provider_simulation":{"mode":"openrouter-simulator","base_url":sim.base_url},
                        "execution_limits":request_limits()}
                    result=execute(settings,"openrouter-test",str(Path(tmp)/"run"),NODE)
                    self.assertTrue(result["verified"])
                    self.assertEqual(result["provider_mode"],"openrouter-simulator")
                    self.assertEqual(result["ledger"]["pending"],0)
                    self.assertEqual(result["attempts"][0]["cost"],"1/500000")
                    self.assertEqual(result["attempts"][0]["model_snapshot"],PROFILES[model]["canonical_slug"])
                    observed_usage=result["attempts"][0]["usage"]
                    self.assertEqual({key:value for key,value in observed_usage.items() if key not in ("reported_cost_usd","requests")},{
                        "input_tokens":216,"output_tokens":28,"cache_read_tokens":20,
                        "cache_write_tokens":4,"reasoning_tokens":8})
                    self.assertEqual(F(observed_usage["reported_cost_usd"]),F(1,500000))
                    self.assertEqual(len(observed_usage["requests"]),2)
                    # Mini's second scripted turn is a bash call; Pi's is text only, so 0 is the scripted truth.
                    expected_tools=[1,1] if harness==MINI else [1,0]
                    self.assertEqual([row["tool_calls"] for row in observed_usage["requests"]],expected_tools)
                    self.assertEqual([row["prompt_tokens_total"] for row in observed_usage["requests"]],[120,120])
                    self.assertTrue(all(row["input_payload_bytes"]<=8192 for row in observed_usage["requests"]))
                    self.assertTrue(all(not row["limit_violations"] for row in observed_usage["requests"]))
                    self.assertEqual(len(sim.requests),2)
                    for request in sim.requests:
                        self.assertEqual(request["path"],"/api/v1/chat/completions")
                        self.assertEqual(request["authorization"],DUMMY_AUTH)
                        body=request["body"]
                        self.assertEqual(body["model"],PROFILES[model]["canonical_slug"])
                        self.assertEqual(body["provider"],provider_routing(PROFILES[model]["upstream"]))
                        self.assertNotIn("plugins",body)
                        self.assertNotIn("models",body)
                        self.assertLessEqual(len(json.dumps({"messages":body["messages"],"tools":body["tools"]},
                            ensure_ascii=False,separators=(",",":")).encode("utf-8")),8192)
                    if harness==PI:
                        self.assertTrue(all(r["body"]["stream"] is True for r in sim.requests))
                        self.assertTrue(all(r["body"]["stream_options"]["include_usage"] is True for r in sim.requests))
                        self.assertTrue(all(r["body"]["max_completion_tokens"]==128 for r in sim.requests))
                    else:
                        self.assertTrue(all(r["body"]["usage"]=={"include":True} for r in sim.requests))
                        self.assertTrue(all(r["body"]["max_tokens"]==128 for r in sim.requests))

    @unittest.skipUnless(NODE and Path(NODE).is_absolute(),"absolute Node executable required")
    def test_mvp_rejects_non_loopback_or_real_endpoint_before_creating_workspace(self):
        model=next(iter(PROFILES))
        for url in ("https://openrouter.ai/api/v1","http://localhost:12345/api/v1"):
            with self.subTest(url=url),tempfile.TemporaryDirectory() as tmp:
                settings={"task":"Create answer.txt","initial":{"model":model,"harness":MINI},
                    "fallback":{"model":model,"harness":PI},"budget":"1","attempt_cap":"1/4",
                    "verification_cap":"1/100","provider_simulation":{"mode":"openrouter-simulator","base_url":url},
                    "execution_limits":request_limits()}
                work=Path(tmp)/"work"
                with self.assertRaisesRegex(ValueError,"loopback"):
                    execute(settings,"rejected",str(work),NODE)
                self.assertFalse(work.exists())

    @unittest.skipUnless(NODE and Path(NODE).is_absolute(),"absolute Node executable required")
    def test_provider_http_errors_are_single_attempt_and_fail_closed(self):
        for harness in (MINI,PI):
            for status in (402,429,503):
                model=next(iter(PROFILES))
                with self.subTest(harness=harness,status=status),OpenRouterSimulator([{"status":status,"json":{"error":{"message":"simulated"}}}]) as sim,tempfile.TemporaryDirectory() as tmp:
                    settings={"task":"Create answer.txt","initial":{"model":model,"harness":harness},
                        "fallback":{"model":model,"harness":harness},"budget":"1/100",
                        "attempt_cap":"1/1000","verification_cap":"1/10000",
                        "provider_simulation":{"mode":"openrouter-simulator","base_url":sim.base_url},
                        "execution_limits":request_limits()}
                    with self.assertRaisesRegex(RuntimeError,"spend unknown"):
                        execute(settings,"http-error",str(Path(tmp)/"run"),NODE)
                    self.assertEqual(len(sim.requests),1)
                    ledger=Ledger(Path(tmp)/"run/ledger.sqlite")
                    try:
                        self.assertEqual(ledger.totals("http-error"),(F(0),F(4,10000),4))
                    finally:
                        ledger.close()

    @unittest.skipUnless(NODE and Path(NODE).is_absolute(),"absolute Node executable required")
    def test_streamed_provider_rate_limit_is_not_retried(self):
        model=next(iter(PROFILES))
        with OpenRouterSimulator([sse_error_response(PROFILES[model]["canonical_slug"])]) as sim,tempfile.TemporaryDirectory() as tmp:
            settings={"task":"Create answer.txt","initial":{"model":model,"harness":PI},
                "fallback":{"model":model,"harness":PI},"budget":"1/100",
                "attempt_cap":"1/1000","verification_cap":"1/10000",
                "provider_simulation":{"mode":"openrouter-simulator","base_url":sim.base_url},
                "execution_limits":request_limits()}
            with self.assertRaisesRegex(RuntimeError,"spend unknown"):
                execute(settings,"stream-rate-limit",str(Path(tmp)/"run"),NODE)
            self.assertEqual(len(sim.requests),1)
            self.assertTrue(sim.requests[0]["body"]["stream"])
            self.assertEqual(sim.requests[0]["authorization"],DUMMY_AUTH)
            ledger=Ledger(Path(tmp)/"run/ledger.sqlite")
            try:
                self.assertEqual(ledger.totals("stream-rate-limit"),(F(0),F(4,10000),4))
            finally:
                ledger.close()

    @unittest.skipUnless(NODE and Path(NODE).is_absolute(),"absolute Node executable required")
    def test_missing_billing_and_incomplete_response_never_verify(self):
        model=next(iter(PROFILES))
        request_model=PROFILES[model]["canonical_slug"]
        for harness in (MINI,PI):
            for case in ("missing_cost","incomplete"):
                response=(chat_response(request_model,("bash",{"command":"echo COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT"}),include_usage=False)
                    if harness==MINI and case=="missing_cost" else None)
                if harness==PI and case=="missing_cost":
                    response=sse_response(request_model,("write",{"path":"answer.txt","content":"correct"}),include_usage=False)
                if harness==MINI and case=="incomplete":
                    response=chat_response(request_model,text="truncated",incomplete=True)
                if harness==PI and case=="incomplete":
                    response=sse_response(request_model,text="truncated",include_usage=False,incomplete=True)
                with self.subTest(harness=harness,case=case),OpenRouterSimulator([response]) as sim,tempfile.TemporaryDirectory() as tmp:
                    settings={"task":"Create answer.txt","initial":{"model":model,"harness":harness},
                        "fallback":{"model":model,"harness":harness},"budget":"1/100",
                        "attempt_cap":"1/1000","verification_cap":"1/10000",
                        "provider_simulation":{"mode":"openrouter-simulator","base_url":sim.base_url},
                        "execution_limits":request_limits()}
                    with self.assertRaisesRegex(RuntimeError,"spend unknown"):
                        execute(settings,"uncertain",str(Path(tmp)/"run"),NODE)
                    self.assertEqual(len(sim.requests),1)
                    ledger=Ledger(Path(tmp)/"run/ledger.sqlite")
                    try:
                        self.assertEqual(ledger.totals("uncertain"),(F(0),F(4,10000),4))
                    finally:
                        ledger.close()

    @unittest.skipUnless(NODE and Path(NODE).is_absolute(),"absolute Node executable required")
    def test_process_timeout_kills_simulated_agent_and_leaves_spend_unknown(self):
        model=next(iter(PROFILES))
        for harness in (MINI,PI):
            with self.subTest(harness=harness),OpenRouterSimulator(actions_for(PROFILES[model]["canonical_slug"],harness),delay_seconds=8) as sim,tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp)
                command=((sys.executable,str(ROOT/"probes/mini/adapter.py")) if harness==MINI else
                         (NODE,str(ROOT/"probes/pi/adapter.mjs")))+("--openrouter-simulator",sim.base_url,"--upstream",PROFILES[model]["upstream"])
                config=Config(model,harness)
                runner=ProcessRunner(root/"work",{config:command},timeout=5,
                    request_limits=request_limits())
                ledger=Ledger(root/"ledger.sqlite")
                try:
                    with self.assertRaisesRegex(TimeoutError,"spend unknown"):
                        run_task("Create answer.txt","timeout",config,runner,lambda *_:(None,F(0)),F(1,100),F(1,100),ledger=ledger)
                    self.assertEqual(ledger.totals("timeout"),(F(0),F(1,100),1))
                finally:
                    ledger.close()
                self.assertEqual(len(sim.requests),1)


if __name__=="__main__":
    unittest.main()
