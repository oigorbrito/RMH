import unittest
from fractions import Fraction as F
from scripts.candidate_runtime import Config,Outcome,Action,run_task

class RuntimeTests(unittest.TestCase):
    def run_case(self,kind,target,budget=F(5),status="running",fee=F(1,10)):
        calls=[]
        def runner(task,execution,config,previous,cap):
            calls.append((execution,config,previous,cap))
            return Outcome("artifact-"+str(len(calls)),F(1),status)
        def policy(config,result,cap):
            return Action(kind,target),fee
        result=run_task("task","unique",Config("m","h"),runner,policy,budget,F(2),2,F(1,10))
        return result,calls
    def test_all_actions(self):
        for kind,target in [("continue",Config("m","h")),("retry",Config("m","h")),
                            ("model",Config("n","h")),("harness",Config("m","i")),
                            ("joint",Config("n","i"))]:
            with self.subTest(kind=kind):
                result,calls=self.run_case(kind,target)
                self.assertEqual(result.spent,F(21,10))
                self.assertEqual(result.events[1].kind,kind)
                self.assertEqual(calls[1][1],target)
                self.assertEqual(calls[1][0],"unique:0" if kind=="continue" else "unique:1")
                self.assertEqual(calls[1][2],"artifact-1" if kind=="continue" else None)
    def test_budget_reservation(self):
        result,calls=self.run_case("retry",Config("m","h"),F(3))
        self.assertEqual((len(calls),result.spent,result.reason),(1,F(11,10),"budget"))
    def test_stop(self):
        result,calls=self.run_case("stop",None)
        self.assertEqual((len(calls),result.spent,result.reason),(1,F(11,10),"policy_stop"))
    def test_invalid_transition(self):
        with self.assertRaises(ValueError): self.run_case("model",Config("m","i"))
        with self.assertRaises(ValueError): self.run_case("continue",Config("m","h"),status="completed")
    def test_overrun_fails_closed(self):
        with self.assertRaises(RuntimeError):
            run_task("t","id",Config("m","h"),lambda *a:Outcome("a",F(3),"completed"),
                     lambda *a:(Action("stop"),F(0)),F(4),F(2))
        with self.assertRaises(RuntimeError): self.run_case("stop",None,fee=F(1))
    def test_unknown_runner_failure_not_retried(self):
        calls=[]
        def runner(*a):
            calls.append(a)
            raise TimeoutError("unknown spend")
        with self.assertRaises(TimeoutError):
            run_task("t","id",Config("m","h"),runner,lambda *a:(Action("stop"),F(0)),F(4),F(2))
        self.assertEqual(len(calls),1)
