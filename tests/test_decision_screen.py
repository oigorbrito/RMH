import json
import unittest
from pathlib import Path
from fractions import Fraction as F
from scripts.decision_screen import jev_screen, screen, spend_gate
from scripts.offline_replay import Trial
from scripts.policy_eval import Observation, timeout_restart

class DecisionScreenTests(unittest.TestCase):
    def test_historical_jev(self):
        data=json.loads((Path(__file__).parent/"fixtures/jev_lite_decision.json").read_text())
        self.assertEqual(data["source_blob"],"f34c6aeafe003bc1220becb95a1eb2b2bf5bba24")
        results=jev_screen(data)
        self.assertEqual(len(results),36)
        self.assertEqual(results["pi/jah-auto-t75"].successes,42)
        e=results["mswe->pi/agent_exception"]
        self.assertEqual((e.tp,e.fp,e.fn,e.tn,e.recovered,e.lost),(15,3,10,46,5,1))
        self.assertEqual(e.result.successes,53)
        self.assertEqual(jev_screen(data,F(1,100))["mswe->pi/agent_exception"].result.cost,
                         e.result.cost+F(74,100))
        data["rows"].append(data["rows"][0])
        with self.assertRaises(ValueError): jev_screen(data)

    def test_missing_elapsed_not_zero(self):
        o=Observation(None,F(1),False,None)
        self.assertEqual(timeout_restart("b",F(0))(o,("b",)),"stop")
        self.assertEqual(spend_gate("b",F(0))(o,("b",)),"b")

    def test_spend_controls(self):
        arms={"a":{"t":Trial(False,F(1))},"b":{"t":Trial(True,F(2))}}
        results=screen(arms)
        self.assertEqual(results["a -> b @ 1"].result.cost,F(3))
        self.assertEqual(results["a -> b @ 1"].recovered,1)
        self.assertEqual(results["a -> b @ 2"].result.successes,0)
        with self.assertRaises(ValueError):
            screen({"a":arms["a"],"b":{"other":Trial(True,F(2))}})
