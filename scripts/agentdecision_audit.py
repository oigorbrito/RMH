"""Recompute published DecisionGym-Shift tool-selection accuracy; no inference."""
import gzip
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

REVISION="f188132349fe95d96990cfb7d5b34f473374efde"
def read_lines(path):
    with gzip.open(path,"rt",encoding="utf-8") as f:
        return [json.loads(line) for line in f]

def score(root, model):
    root=Path(root)
    files=[root/"corpus.json",root/"occurrences.jsonl.gz",root/f"answers_{model}.jsonl.gz"]
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    corpus=json.loads(files[0].read_text())
    eligible=set(corpus["eligible_tasks"])
    if len(eligible)!=100:
        raise ValueError("expected 100 eligible tasks")
    answers={}
    for a in read_lines(files[2]):
        if a["qhash"] in answers or a["model"]!=model or a["variant"]!="main":
            raise ValueError("duplicate or mismatched answer")
        answers[a["qhash"]]=a
    scores=defaultdict(list); must=defaultdict(list)
    seen=set(); n=0
    for occ in read_lines(files[1]):
        if occ["task"] not in eligible: continue
        key=(occ["task"],occ["source"],occ["step"])
        if key in seen: raise ValueError("duplicate occurrence")
        seen.add(key)
        options=occ["gold_aux"]["acceptable_tools"] or [occ["gold"]]
        acceptable={str(o).strip().lower() for o in options}
        answer=answers.get(occ["qhash"])
        correct=bool(answer and answer.get("valid") and not answer.get("error") and
                     isinstance(answer.get("answer"),str) and
                     answer["answer"].strip().lower() in acceptable)
        scores[occ["task"]].append(correct)
        if acceptable=={"request_clarification"}: must[occ["task"]].append(correct)
        n+=1
    if set(scores)!=eligible:
        raise ValueError("missing eligible task")
    mean=lambda d: sum(sum(v)/len(v) for v in d.values())/len(d) if d else None
    return {"model":model,"tasks":len(scores),"occurrences":n,"unique_answers":len(answers),
            "accuracy":mean(scores),"must_ask_accuracy":mean(must),"must_ask_tasks":len(must),
            "sum_reported_usd":sum(a.get("cost_usd") or 0 for a in answers.values()),"sha256":hashes}

if __name__=="__main__":
    print(json.dumps({"revision":REVISION,"results":[score(sys.argv[1],m) for m in ("jev","e12","e28")]},indent=2))
