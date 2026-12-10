import unittest
from fractions import Fraction as F
from scripts.offline_replay import Trial, index_trials, fixed, oracle_restart, action_kind, pareto

class ReplayTests(unittest.TestCase):
    def setUp(self):
        self.a = index_trials([("a", Trial(True,F(1))), ("b",Trial(False,F(2)))])
        self.b = index_trials([("a", Trial(False,F(9))), ("b",Trial(True,F(3)))])
    def test_fixed_charges_failures(self):
        self.assertEqual(fixed(self.a).cpa,F(3))
    def test_oracle_restart_and_overhead(self):
        r=oracle_restart(self.a,self.b,F(1))
        self.assertEqual((r.successes,r.cost,r.escalations,r.cpa),(2,F(7),1,F(7,2)))
    def test_missing_and_duplicate(self):
        for rows in [[], [("a",Trial(True,F(1))),("a",Trial(False,F(1)))]]:
            with self.assertRaises(ValueError): index_trials(rows)
        for c in [None,F(-1),0.1]:
            with self.assertRaises(ValueError): Trial(True,c)
        with self.assertRaises(ValueError): Trial(1,F(1))
        with self.assertRaises(ValueError): oracle_restart(self.a,{"c":Trial(True,F(1))})
        with self.assertRaises(ValueError): oracle_restart(self.a,self.b,F(-1))
    def test_zero_success(self):
        self.assertIsNone(fixed({"a":Trial(False,F(1))}).cpa)
    def test_actions(self):
        for x,k in [(("m","h"),"retry"),(("n","h"),"model"),(("m","i"),"harness"),(("n","i"),"joint")]:
            self.assertEqual(action_kind(("m","h"),x),k)
    def test_frontier(self):
        self.assertEqual(set(pareto({"a":fixed(self.a),"b":fixed(self.b),"ab":oracle_restart(self.a,self.b)})),{"ab"})
        with self.assertRaises(ValueError): pareto({"a":fixed(self.a),"b":fixed({"a":Trial(True,F(1))})})
