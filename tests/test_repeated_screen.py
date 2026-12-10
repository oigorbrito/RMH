import json
import unittest
from pathlib import Path

from scripts.repeated_screen import screen


class RepeatedScreenTests(unittest.TestCase):
    def test_harnessmark(self):
        data=json.loads((Path(__file__).parent/"fixtures/harnessmark_repeat.json").read_text())
        self.assertEqual(len(data["rows"]),560)
        results,detail=screen(data)
        self.assertEqual(len(results),812)
        cheap=("deepseek-v4p1-flash","opencode-v2")
        r=results[("retry",cheap,cheap,"oracle")]
        self.assertEqual((r.successes,r.tasks,r.escalations),(60,60,12))
        self.assertAlmostEqual(float(r.cpa),0.208893,places=6)
        self.assertEqual(detail[("retry",cheap,cheap,"exception")].tp,0)
        self.assertEqual(len(screen(data,False)[0]),1056)
        adaptive=detail[("adaptive",cheap,"all","synthetic-estimates")]
        self.assertEqual(adaptive.result.tasks,60)
        self.assertEqual(adaptive.decision_cost,0)
        self.assertEqual(adaptive.result.escalations,adaptive.tp+adaptive.fp)
        self.assertEqual(adaptive.result.successes,48)
        data["rows"].append(data["rows"][0])
        with self.assertRaises(ValueError):
            screen(data)
