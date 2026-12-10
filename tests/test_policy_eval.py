import unittest
from fractions import Fraction as F

from scripts.offline_replay import Trial
from scripts.policy_eval import (
    Case,
    Observation,
    choose_action,
    evaluate,
    signal_retry,
    timeout_restart,
)


class PolicyTests(unittest.TestCase):
    def cases(self):
        return [
            Case("a",Trial(False,F(1)),Observation(F(10),F(1),True,False),
                 {"retry":Trial(True,F(2)),"switch":Trial(False,F(3))},F(1,10)),
            Case("b",Trial(True,F(1)),Observation(F(2),F(1),True,True),
                 {"retry":Trial(False,F(2)),"switch":Trial(True,F(3))},F(1,10)),
            Case("c",Trial(False,F(1)),Observation(F(2),F(1),False,None),
                 {"retry":Trial(True,F(2)),"switch":Trial(True,F(3))},F(1,10)),
        ]
    def test_observable_policy_accounts_false_escalation(self):
        r=evaluate(self.cases(),signal_retry("retry"))
        self.assertEqual((r.tp,r.fp,r.fn,r.tn,r.recovered,r.lost),(1,1,1,0,1,1))
        self.assertEqual((r.result.successes,r.result.cost,r.result.escalations),(1,F(73,10),2))
        self.assertEqual(r.decision_cost,F(3,10))
    def test_completed_elapsed_policy(self):
        r=evaluate(self.cases(),timeout_restart("retry",F(5)))
        self.assertEqual((r.result.successes,r.result.cost,r.result.escalations),(2,F(53,10),1))
    def test_fixed_policy(self):
        r=evaluate(self.cases(),lambda o,a:"stop")
        self.assertEqual((r.result.successes,r.result.cost),(1,F(33,10)))
    def test_reject_duplicates_unknown_action(self):
        with self.assertRaises(ValueError): evaluate(self.cases()*2,lambda o,a:"stop")
        with self.assertRaises(ValueError): evaluate(self.cases(),lambda o,a:"missing")
    def test_policy_cannot_see_hidden_verdict(self):
        def policy(o,a):
            self.assertFalse(hasattr(o,"success"))
            self.assertEqual(a,("retry","switch"))
            return "stop"
        evaluate(self.cases(),policy)
    def test_economic_choice(self):
        e={"retry":(F(1,2),F(1,10)),"switch":(F(3,4),F(1,2))}
        self.assertEqual(choose_action(e,F(1)),"retry")
        self.assertEqual(choose_action(e,F(2)),"switch")
        self.assertEqual(choose_action(e,F(1,10)),"stop")
        self.assertEqual(choose_action({"retry":(F(-1,2),F(0))},F(10)),"stop")
        with self.assertRaises(ValueError): choose_action({"retry":(F(2),F(0))},F(1))
