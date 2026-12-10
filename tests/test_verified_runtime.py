import tempfile
import unittest
from fractions import Fraction as F
from pathlib import Path

from scripts.candidate_runtime import Action, Config, Outcome, Verification, run_task
from scripts.cost_ledger import Ledger


class VerifiedRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.ledger=Ledger(Path(self.temp.name)/"cost.db")
        self.addCleanup(self.ledger.close)
        self.a=Config("small","mini")
        self.b=Config("large","pi")
    def test_verification_controls_restart_and_checks_last_attempt(self):
        calls=[]
        def runner(task,execution,config,previous,cap):
            return Outcome(execution,F(1,10),"completed")
        def verifier(task,execution,config,outcome,cap):
            calls.append(execution)
            return Verification(config==self.b,F(1,50))
        def policy(config,outcome,verdict,cap):
            return (Action("stop") if verdict.passed else Action("joint",self.b),F(1,100))
        run=run_task("t","verified",self.a,runner,policy,F(1),F(1,4),
                     decision_cap=F(1,100),ledger=self.ledger,verifier=verifier,verification_cap=F(1,50))
        self.assertEqual(calls,["verified:0","verified:1"])
        self.assertEqual([x.verification.passed for x in run.events],[False,True])
        self.assertEqual(run.spent,F(1,4))
        self.assertEqual(self.ledger.totals("verified"),(F(1,4),F(0),0))
    def test_verifier_unknown_cost_blocks_reentry(self):
        def bad(*args): raise TimeoutError("unknown")
        with self.assertRaises(TimeoutError):
            run_task("t","unknown",self.a,lambda *a:Outcome("x",F(1,10),"completed"),None,
                     F(1),F(1,4),ledger=self.ledger,verifier=bad,verification_cap=F(1,20))
        self.assertEqual(self.ledger.totals("unknown"),(F(1,10),F(1,20),1))
        with self.assertRaises(RuntimeError): self.ledger.reserve("unknown",10,"runner",F(1,10))
    def test_verifier_overrun_is_recorded_and_blocks_future_calls(self):
        with self.assertRaisesRegex(RuntimeError,"cap violation"):
            run_task("t","overrun",self.a,lambda *a:Outcome("x",F(1,10),"completed"),None,
                     F(1),F(1,4),ledger=self.ledger,
                     verifier=lambda *a:Verification(True,F(1,5)),verification_cap=F(1,20))
        self.assertEqual(self.ledger.totals("overrun"),(F(3,10),F(0),0))
        with self.assertRaises(RuntimeError):
            self.ledger.reserve("overrun",10,"runner",F(1,10))

    def test_final_incorrect_verdict_is_not_success(self):
        checks=[]
        def runner(task,execution,config,previous,cap):
            return Outcome(execution,F(1,10),"completed")
        def verifier(task,execution,config,outcome,cap):
            checks.append(execution)
            return Verification(False,F(0))
        def policy(config,outcome,verdict,cap):
            return Action("retry",config),F(0)
        run=run_task("t","wrong-final",self.a,runner,policy,F(1),F(1,4),
                     verifier=verifier,verification_cap=F(0))
        self.assertEqual(checks,["wrong-final:0","wrong-final:1"])
        self.assertEqual(run.reason,"call_limit")
        self.assertFalse(run.events[-1].verification.passed)

    def test_no_budget_for_verifier_is_not_success(self):
        run=run_task("t","noverify",self.a,lambda *a:Outcome("x",F(1,4),"completed"),None,
                     F(1,4),F(1,4),ledger=self.ledger,
                     verifier=lambda *a:Verification(True,F(1,10)),verification_cap=F(1,10))
        self.assertEqual(run.reason,"verification_budget")
        self.assertIsNone(run.events[0].verification)
