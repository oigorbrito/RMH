"""Offline checks for the operational preflight manifest. None of these enables execution."""
import copy
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.operational_preflight import (
    COMPLETE_NOT_EXECUTED,
    GAP,
    NOT_AUTHORIZED,
    evaluate,
)

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "examples" / "operational-preflight.template.json"
SECRET_SHAPES = re.compile(r"sk-[A-Za-z0-9_-]{8,}|Bearer\s+\S+|api[_-]?key\s*[:=]", re.IGNORECASE)


def complete_manifest():
    """Placeholder-valued manifest, used only in memory to exercise the classifier."""
    return {
        "status": "AUTHORIZED", "execution_enabled": True,
        "provider": {"name": "placeholder", "endpoint": "https://example.invalid/v1",
                     "credential_env_var": "PLACEHOLDER_ENV"},
        "model": {"id": "placeholder-model", "snapshot": "placeholder-snapshot",
                  "tariffs_per_million_tokens": {"input": "1", "cached_input": "1", "output": "1"},
                  "currency": "USD", "tariff_source": "placeholder", "tariff_checked_at": "placeholder"},
        "limits": {"per_attempt_usd": "1/10", "total_usd": "1", "provider_enforced_total_cap": True,
                   "max_input_tokens_per_call": 8192, "max_output_tokens_per_call": 128,
                   "timeout_seconds": 60, "max_concurrency": 1, "max_attempts_per_task": 2},
        "task_set": {"manifest": "placeholder", "revision_or_digest": "placeholder",
                     "task_ids": ["placeholder-task"]},
        "isolation": {"runner": "placeholder", "image_digests": ["sha256:placeholder"],
                      "network_allowlist": ["placeholder"], "independent_verifier": "placeholder",
                      "artifact_retention": "placeholder", "kill_and_timeout_evidence": "placeholder"},
        "approval": {"maintainer": "placeholder", "record": "placeholder",
                     "approved_at": "placeholder", "paid_inference_authorized": True},
    }


class TemplateTests(unittest.TestCase):
    def test_template_is_not_authorized_and_stays_that_way(self):
        template = json.loads(TEMPLATE.read_text(encoding="utf-8"))
        result = evaluate(template)
        self.assertEqual(result["verdict"], NOT_AUTHORIZED)
        self.assertEqual(template["status"], "NOT_AUTHORIZED")
        self.assertFalse(template["execution_enabled"])
        self.assertFalse(template["approval"]["paid_inference_authorized"])

    def test_template_contains_no_credential_material(self):
        text = TEMPLATE.read_text(encoding="utf-8")
        self.assertIsNone(SECRET_SHAPES.search(text))
        self.assertIsNone(json.loads(text)["provider"]["credential_env_var"])

    def test_cli_exits_non_zero_for_template(self):
        result = subprocess.run([sys.executable, "-m", "scripts.operational_preflight", str(TEMPLATE)],
                                cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT)},
                                capture_output=True, text=True, timeout=60, check=False)
        self.assertEqual(result.returncode, 2)
        self.assertIn(NOT_AUTHORIZED, result.stdout)

    def test_cli_fails_closed_on_unreadable_or_non_object_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text("[1]", encoding="utf-8")
            for target in (Path(tmp) / "missing.json", bad):
                result = subprocess.run([sys.executable, "-m", "scripts.operational_preflight", str(target)],
                                        cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT)},
                                        capture_output=True, text=True, timeout=60, check=False)
                self.assertEqual(result.returncode, 2, target)
                self.assertIn(NOT_AUTHORIZED, result.stdout)


class ClassifierTests(unittest.TestCase):
    def test_complete_manifest_is_complete_but_never_executed(self):
        result = evaluate(complete_manifest())
        self.assertEqual(result["verdict"], COMPLETE_NOT_EXECUTED)
        self.assertIn("still does not execute", result["reasons"][0])

    def test_authorization_flags_are_all_required(self):
        for path, value in ((("status",), "PENDING"), (("execution_enabled",), False),
                            (("approval", "paid_inference_authorized"), False)):
            manifest = complete_manifest()
            target = manifest
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = value
            self.assertEqual(evaluate(manifest)["verdict"], NOT_AUTHORIZED, path)

    def test_missing_cap_or_isolation_evidence_is_gap(self):
        manifest = complete_manifest()
        manifest["limits"]["total_usd"] = None
        manifest["isolation"]["kill_and_timeout_evidence"] = ""
        result = evaluate(manifest)
        self.assertEqual(result["verdict"], GAP)
        self.assertIn("limits.total_usd", result["missing"])
        self.assertIn("isolation.kill_and_timeout_evidence", result["missing"])

    def test_local_reservation_is_not_accepted_as_provider_cap(self):
        manifest = complete_manifest()
        manifest["limits"]["provider_enforced_total_cap"] = False
        result = evaluate(manifest)
        self.assertEqual(result["verdict"], GAP)
        self.assertEqual(result["missing"], ["limits.provider_enforced_total_cap"])

    def test_empty_task_list_and_image_digests_are_gap(self):
        manifest = complete_manifest()
        manifest["task_set"]["task_ids"] = []
        manifest["isolation"]["image_digests"] = []
        result = evaluate(manifest)
        self.assertEqual(result["verdict"], GAP)
        self.assertCountEqual(result["missing"], ["task_set.task_ids", "isolation.image_digests"])

    def test_input_must_be_object_and_is_not_mutated(self):
        with self.assertRaises(TypeError):
            evaluate([])  # type: ignore[arg-type]
        manifest = complete_manifest()
        snapshot = copy.deepcopy(manifest)
        evaluate(manifest)
        self.assertEqual(manifest, snapshot)


if __name__ == "__main__":
    unittest.main()
