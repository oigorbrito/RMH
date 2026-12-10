"""Import the pinned public Frontier Shootout records; no network or new inference."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from fractions import Fraction as F

REV="89f10a8fb7cea3d547bac0315a67dbacdf05a78c"
BASE="docs/benchmarks/2026-11-16-frontier-shootout"
FIELDS=["task","checksum","model","harness","version","run","success","cost","elapsed","error","coverage","replacement"]

def import_records(repo, charged=False):
    repo=Path(repo)
    def blob(path):
        return subprocess.check_output(["git","-C",str(repo),"show",f"{REV}:{path}"])
    spec=json.loads(blob(f"{BASE}/analysis-spec.json"))
    rows=[]; excluded={}; sources={}; count=0
    for cell in spec["cells"]:
        path=f"{BASE}/results/shards/{cell['shard']}/trials.jsonl"
        raw=blob(path)
        sources[path]=hashlib.sha256(raw).hexdigest()
        records=[json.loads(line) for line in raw.splitlines()]
        count+=len(records)
        if cell["set"]!="tb":
            continue
        reasons=set()
        if len(records)!=156:
            reasons.add("not 156 records")
        keys=set()
        for r in records:
            u=r["usage"]; f=r["frontier"]
            key=(r["task"],f["attempt"])
            if r["cell"]!=cell["id"] or key in keys:
                raise ValueError("cell or trial identity mismatch")
            keys.add(key)
            if r["termination"] in ("model_error","infra_error","exam_fault"):
                reasons.add("unscored termination")
            if r["grade"] not in ("pass","fail"):
                reasons.add("unknown verdict")
            if u.get("usd") is None or u.get("unpriced",0) or any(
                F(str(v))!=0 for v in (u.get("usd_reserved",0),f.get("first_run_usd_reserved",0),
                                       f.get("replaced_usd_reserved",0))):
                if u.get("usd") is None or not charged:
                    reasons.add("unknown or reserved cost")
        tasks={t for t,n in keys}
        if len(tasks)!=52 or keys!={(t,n) for t in tasks for n in (1,2,3)}:
            reasons.add("incomplete repeated matrix")
        if reasons:
            excluded[cell["id"]]=sorted(reasons)
            continue
        for r in records:
            f=r["frontier"]; u=r["usage"]
            cost=sum((F(str(v)) for v in (u["usd"],f.get("first_run_usd",0),f.get("replaced_usd",0))),F(0))
            if cost<0:
                raise ValueError("negative cost")
            # Conservative independent replay: a timeout is failure even when reward=1.
            success=r["grade"]=="pass" and r["termination"]=="completed" and not r["consent_violation"] and not r["approval_stop"]
            # Benchmark revision and task ID are identity pins, not a per-task checksum.
            rows.append([r["task"],"terminal-bench-2.1@d49e28f1:"+r["task"],cell["model"],cell["harness"],
                         REV+":"+cell["id"],f["attempt"],success,str(cost),str(F(r["wall_ms"],1000)),
                         r["termination"] in ("harness_error","timeout"),"partial" if charged and (u.get("unpriced",0) or any(F(str(v))!=0 for v in (u.get("usd_reserved",0),f.get("first_run_usd_reserved",0),f.get("replaced_usd_reserved",0)))) else "complete",bool(f.get("rerun"))])
    if count!=6530 or len(sources)!=40:
        raise ValueError("incomplete source snapshot")
    if not rows:
        raise ValueError("no eligible complete-cost cell")
    return {"source_revision":REV,"source_rows":count,"sources":sources,"charged_sensitivity":charged,"excluded":excluded,"fields":FIELDS,"rows":rows}

if __name__=="__main__":
    output=import_records(sys.argv[1], "--charged" in sys.argv[3:])
    Path(sys.argv[2]).write_text(json.dumps(output,separators=(",",":"))+"\n")
    print("eligible rows",len(output["rows"]),"excluded cells",len(output["excluded"]))
