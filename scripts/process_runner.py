"""External-process protocol for offline contract validation only.
Trusted local executable, no shell, no inherited environment, fresh workspace.
Not an OS sandbox: run inside an externally isolated environment.
No paid-provider adapter or cap enforcement is implied.
"""
import json
import os
import re
import signal
import subprocess
from fractions import Fraction as F
from pathlib import Path

from scripts.candidate_runtime import Config, Outcome


def terminate_process_tree(proc):
    if os.name=="nt":
        system_root=os.environ.get("SYSTEMROOT")
        taskkill=Path(system_root or "C:/Windows")/"System32"/"taskkill.exe"
        if not taskkill.is_file():
            raise RuntimeError("Windows taskkill.exe is unavailable")
        result=subprocess.run([str(taskkill),"/PID",str(proc.pid),"/T","/F"],
                              stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                              timeout=10,check=False,
                              env={"SYSTEMROOT":system_root or "C:/Windows"})
        if result.returncode!=0 and proc.poll() is None:
            raise RuntimeError("taskkill failed to terminate process tree")
    else:
        os.killpg(proc.pid,signal.SIGKILL)
    try:
        proc.communicate(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.communicate()
        raise RuntimeError("process tree cleanup did not close pipes") from None

class ProcessRunner:
    def __init__(self,root,commands,timeout: float=10,request_limits=None):
        self.root=Path(root).resolve()
        self.root.mkdir(parents=True,exist_ok=True)
        self.commands=dict(commands)
        if not self.commands or any(not isinstance(k,Config) or not isinstance(v,tuple)
            or not v or any(not isinstance(a,str) or not a for a in v)
            or not Path(v[0]).is_absolute() for k,v in self.commands.items()):
            raise ValueError("trusted absolute executable and exact config required")
        if not isinstance(timeout,(int,float)) or not 0<timeout<=300:
            raise ValueError("invalid timeout")
        self.timeout=timeout
        if request_limits is not None and not isinstance(request_limits,dict):
            raise TypeError("request limits must be an object")
        self.request_limits=request_limits

    def __call__(self,task,execution,config,previous,cap):
        if config not in self.commands:
            raise ValueError("unregistered configuration")
        if not re.fullmatch(r"[A-Za-z0-9_-]+:[0-9]+",execution):
            raise ValueError("invalid execution identity")
        workspace=self.root/execution.replace(":","_")
        if previous is None:
            workspace.mkdir(mode=0o700,exist_ok=False)
        else:
            if not workspace.is_dir() or not (workspace/"state.json").is_file():
                raise ValueError("missing continuation state")
            state=json.loads((workspace/"state.json").read_text())
            expected={"artifact":previous,"task":task,"model":config.model,
                      "harness":config.harness,"status":"running"}
            if state!=expected:
                raise ValueError("continuation identity mismatch")
        request={"task":task,"execution":execution,"model":config.model,
                 "harness":config.harness,"previous":previous,"cap":str(cap)}
        if self.request_limits is not None:
            request["request_limits"]=self.request_limits
        env={"PATH":"/usr/bin:/bin","HOME":str(workspace),"LANG":"C.UTF-8"}
        # Keep the child environment minimal, but Windows shell discovery requires these
        # two OS-provided variables when SDK fixtures execute local commands.
        if os.name == "nt":
            for name in ("COMSPEC", "SystemRoot"):
                value=os.environ.get(name)
                if value:
                    env[name]=value
        proc=subprocess.Popen(self.commands[config],cwd=workspace,env=env,
                              stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE,text=True,start_new_session=True)
        try:
            output,_err=proc.communicate(json.dumps(request),timeout=self.timeout)
        except subprocess.TimeoutExpired:
            terminate_process_tree(proc)
            raise TimeoutError("external process timed out; spend unknown") from None
        if proc.returncode:
            raise RuntimeError("external process failed; spend unknown")
        try:
            reply=json.loads(output)
            if (not isinstance(reply,dict) or set(reply)-{"artifact","cost","status","usage"}
                    or not {"artifact","cost","status"}<=set(reply) or not isinstance(reply["cost"],str)):
                raise ValueError("invalid response")
            result=Outcome(reply["artifact"],F(reply["cost"]),reply["status"],reply.get("usage"))
        except (ValueError,TypeError,KeyError,ZeroDivisionError) as e:
            raise RuntimeError("invalid external outcome; spend unknown") from e
        # Persist only the opaque handle; no claim that task artifacts are isolated.
        (workspace/"state.json").write_text(json.dumps({"artifact":result.artifact,"task":task,"model":config.model,
            "harness":config.harness,"status":result.status}))
        return result
