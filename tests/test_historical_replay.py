"""Historical replay regression: source-derived fixture, not a new benchmark."""
import json
import unittest
from pathlib import Path
from fractions import Fraction as F
from scripts.offline_replay import Trial, index_trials, fixed, oracle_restart, pareto

class HistoricalReplayTests(unittest.TestCase):
    def test_frontier_harness(self):
        data=json.loads((Path(__file__).parent/"fixtures"/"frontier_harness_v1.json").read_text())
        self.assertEqual(data["source_blob"],"00ce29e31de583bfdaf7d1e222f9ca30802b66f4")
        arms={k:index_trials((r["task"],Trial(r["success"],F(r["cost"]))) for r in rows)
              for k,rows in data["configurations"].items()}
        self.assertEqual(len(arms),5)
        self.assertTrue(all(len(x)==30 for x in arms.values()))
        results={k:fixed(v) for k,v in arms.items()}
        results.update({a+" -> "+b:oracle_restart(x,y) for a,x in arms.items() for b,y in arms.items() if a!=b})
        self.assertEqual(len(results),25)
        self.assertEqual(set(pareto(results)),{"exo","pi-responses","pi-responses -> exo","codex -> exo"})
        # Published totals rounded to seven decimal places; preserve exact fixture costs.
        self.assertLess(abs(results["pi-responses -> exo"].cost-F("53.7930726")), F("0.00000005"))
        self.assertEqual(results["codex -> exo"].successes,22)
        self.assertLess(abs(results["codex -> exo"].cost-F("75.6465345")), F("0.00000005"))
