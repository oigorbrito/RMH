import unittest
from scripts.mvp import execute

class MVPValidationTests(unittest.TestCase):
    def test_reject_unapproved_model_and_unknown_fields(self):
        settings={"task":"Create answer.txt","initial":{"model":"real","harness":"pi@1.8.0"},
          "fallback":{"model":"fixture-strong","harness":"pi@1.8.0"},"budget":"1","attempt_cap":"1/4","verification_cap":"1/100"}
        with self.assertRaisesRegex(ValueError,"offline fixture"):
            execute(settings,"r","/tmp/not-created-rmh")
        settings["initial"]["model"]="fixture-cheap"
        settings["secret"]="not allowed"
        with self.assertRaisesRegex(ValueError,"invalid settings"):
            execute(settings,"r","/tmp/not-created-rmh")
