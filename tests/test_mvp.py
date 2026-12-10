import tempfile
import unittest
from fractions import Fraction as F
from pathlib import Path

from scripts.candidate_runtime import Config, Outcome, Verification
from scripts.mvp import build_economic_policy, execute


class MVPValidationTests(unittest.TestCase):
    def test_economic_policy_is_conservative_without_estimates(self):
        current=Config("fixture-cheap","mini-swe-agent@2.4.6")
        policy,_,_=build_economic_policy({"retry":current},{
            "mode":"economic","value_per_success":"1","decision_fee":"0","estimates":{}})
        action,fee=policy(current,Outcome("a",F(1,10),"completed"),Verification(False,F(0)),F(0))
        self.assertEqual((action.kind,action.target,fee),("stop",None,F(0)))

    def test_negative_intervention_stops(self):
        current=Config("fixture-cheap","mini-swe-agent@2.4.6")
        target=Config("fixture-strong","mini-swe-agent@2.4.6")
        spec={"mode":"economic","value_per_success":"1","decision_fee":"0",
              "estimates":{"model":{"delta_success":"1/10","incremental_cost":"1/2",
              "provenance":{"class":"synthetic","source":"unit fixture"}}}}
        policy,_,_=build_economic_policy({"model":target},spec)
        action,_=policy(current,Outcome("a",F(1,10),"completed"),Verification(False,F(0)),F(0))
        self.assertEqual(action.kind,"stop")

    def test_selects_best_of_multiple_estimated_alternatives(self):
        current=Config("fixture-cheap","mini-swe-agent@2.4.6")
        choices={"retry":current,"model":Config("fixture-strong","mini-swe-agent@2.4.6"),
                 "harness":Config("fixture-cheap","pi@1.8.0"),"joint":Config("fixture-strong","pi@1.8.0")}
        spec={"mode":"economic","value_per_success":"1","decision_fee":"0","estimates":{
            "retry":{"delta_success":"1/10","incremental_cost":"1/10","provenance":{"class":"synthetic","source":"fixture"}},
            "model":{"delta_success":"1/2","incremental_cost":"1/10","provenance":{"class":"synthetic","source":"fixture"}},
            "harness":{"delta_success":"1/4","incremental_cost":"1/10","provenance":{"class":"synthetic","source":"fixture"}},
            "joint":{"delta_success":"4/5","incremental_cost":"1/10","provenance":{"class":"synthetic","source":"fixture"}}}}
        policy,_,_=build_economic_policy(choices,spec)
        action,_=policy(current,Outcome("a",F(1,10),"completed"),Verification(False,F(0)),F(0))
        self.assertEqual((action.kind,action.target),("joint",choices["joint"]))

    def test_estimate_cost_and_provenance_are_required(self):
        current=Config("fixture-cheap","mini-swe-agent@2.4.6")
        base={"mode":"economic","value_per_success":"1","decision_fee":"0","estimates":{
            "retry":{"delta_success":"1/2","incremental_cost":"1/10","provenance":{"class":"synthetic","source":"fixture"}}}}
        for mutation in (lambda x:x["estimates"]["retry"].update(incremental_cost=None),
                         lambda x:x["estimates"]["retry"].pop("provenance")):
            invalid={**base,"estimates":{"retry":dict(base["estimates"]["retry"])} }
            mutation(invalid)
            with self.assertRaises((ValueError,TypeError)):
                build_economic_policy({"retry":current},invalid)

    def test_economic_policy_continues_only_when_runner_reports_live_state(self):
        current=Config("fixture-cheap","mini-swe-agent@2.4.6")
        policy,_,_=build_economic_policy({"session":(current,"continue")},{
            "mode":"economic","value_per_success":"1","decision_fee":"0",
            "estimates":{"session":{"delta_success":"1/2","incremental_cost":"1/10",
            "provenance":{"class":"synthetic","source":"unit fixture capability contract"}}}})
        action,_=policy(current,Outcome("opaque",F(1,10),"running"),F(0))
        self.assertEqual((action.kind,action.target),("continue",current))
        stopped,_=policy(current,Outcome("opaque",F(1,10),"completed"),Verification(False,F(0)),F(0))
        self.assertEqual(stopped.kind,"stop")

    def test_policy_receives_only_runtime_verification_not_hidden_label(self):
        current=Config("fixture-cheap","mini-swe-agent@2.4.6")
        policy,_,_=build_economic_policy({"retry":current},{
            "mode":"economic","value_per_success":"1","decision_fee":"0","estimates":{}})
        outcome=Outcome("opaque",F(1,10),"completed")
        verification=Verification(False,F(0))
        self.assertFalse(hasattr(outcome,"success"))
        self.assertFalse(hasattr(verification,"hidden_success"))
        policy(current,outcome,verification,F(0))

    def test_reject_unapproved_model_and_unknown_fields(self):
        settings={"task":"Create answer.txt","initial":{"model":"real","harness":"pi@1.8.0"},
          "fallback":{"model":"fixture-strong","harness":"pi@1.8.0"},"budget":"1","attempt_cap":"1/4","verification_cap":"1/100"}
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError,"offline fixture"):
                execute(settings,"r",str(Path(tmp)/"workspace"))
            settings["initial"]["model"]="fixture-cheap"
            settings["unknown_field"]="not allowed"
            with self.assertRaisesRegex(ValueError,"invalid settings"):
                execute(settings,"r",str(Path(tmp)/"workspace"))

    def test_reject_external_provider_config_before_workspace_creation(self):
        settings={"task":"Create answer.txt","initial":{"model":"fixture-cheap","harness":"pi@1.8.0"},
          "fallback":{"model":"fixture-strong","harness":"pi@1.8.0"},"budget":"1","attempt_cap":"1/4","verification_cap":"1/100",
          "provider":"external","endpoint":"https://provider.invalid","credential_env_var":"RMH_TEST_KEY"}
        with tempfile.TemporaryDirectory() as tmp:
            workspace=Path(tmp)/"workspace"
            with self.assertRaisesRegex(ValueError,"invalid settings"):
                execute(settings,"r",str(workspace))
            self.assertFalse(workspace.exists())
