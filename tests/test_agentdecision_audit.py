import gzip
import json
import tempfile
import unittest
from pathlib import Path
from scripts.agentdecision_audit import score

class AgentDecisionAuditTests(unittest.TestCase):
    def test_missing_answers_count_wrong_and_task_weighting(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            tasks=[f"t{i}" for i in range(100)]
            (p/"corpus.json").write_text(json.dumps({"eligible_tasks":tasks}))
            occ=[{"task":t,"source":"a","step":0,"qhash":t,"gold":"tool",
                  "gold_aux":{"acceptable_tools":["tool"]}} for t in tasks]
            occ.append({"task":"t0","source":"a","step":1,"qhash":"missing",
                        "gold":"request_clarification","gold_aux":{"acceptable_tools":["request_clarification"]}})
            answers=[{"qhash":t,"model":"jev","variant":"main","valid":True,"error":None,
                      "answer":"TOOL","cost_usd":0} for t in tasks]
            for name,rows in (("occurrences.jsonl.gz",occ),("answers_jev.jsonl.gz",answers)):
                with gzip.open(p/name,"wt") as out:
                    for row in rows: out.write(json.dumps(row)+"\n")
            result=score(p,"jev")
            self.assertEqual(result["occurrences"],101)
            self.assertAlmostEqual(result["accuracy"],.995)
            self.assertEqual(result["must_ask_accuracy"],0)
            with gzip.open(p/"answers_jev.jsonl.gz","at") as out:
                out.write(json.dumps(answers[0])+"\n")
            with self.assertRaises(ValueError): score(p,"jev")
