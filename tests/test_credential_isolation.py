"""Credential isolation with a false canary secret.

A fake key and a fake unrelated secret are placed in the parent environment. The offline
simulator runs both harnesses through the real runner. The canary must not reach the child
environment, any provider request, any persisted artifact, the ledger or the result.

Negative control: the same detection method finds the canary when the environment is
inherited, so a passing scan is not vacuous.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.mvp import execute
from scripts.openrouter_config import PROFILES
from tests.test_openrouter_simulator import (
    DUMMY_AUTH,
    MINI,
    NODE,
    PI,
    OpenRouterSimulator,
    actions_for,
    chat_response,
    request_limits,
)

ROOT = Path(__file__).resolve().parents[1]
CANARY = "sk-or-v1-RMH-FAKE-CANARY-0000000000000000"
CANARY_UNRELATED = "RMH-FAKE-CANARY-UNRELATED-0000"
MODEL = next(iter(PROFILES))


def mini_env_dump_actions(model):
    """Mini first writes its child environment into the workspace, then submits."""
    slug = PROFILES[model]["canonical_slug"]
    if os.name == "nt":
        command = 'set > env.txt & echo|set /p="correct" > answer.txt'
    else:
        command = "env > env.txt; printf '%s' correct > answer.txt"
    final = "echo COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT"
    return [chat_response(slug, ("bash", {"command": command})),
            chat_response(slug, ("bash", {"command": final}))]


def scan_tree(root: Path, needle: str):
    """Return every file under root whose bytes contain needle."""
    hits = []
    for path in root.rglob("*"):
        if path.is_file() and needle.encode() in path.read_bytes():
            hits.append(str(path.relative_to(root)))
    return hits


class CanaryNegativeControlTests(unittest.TestCase):
    def test_inherited_environment_would_expose_canary(self):
        """Proves the detector works: an inheriting child does see the canary."""
        code = "import os,sys;sys.stdout.write(os.environ.get('OPENROUTER_API_KEY',''))"
        with patch.dict(os.environ, {"OPENROUTER_API_KEY": CANARY}):
            result = subprocess.run([sys.executable, "-c", code], env=dict(os.environ),
                                    capture_output=True, text=True, timeout=60, check=False)
        self.assertEqual(result.stdout, CANARY)


class AdapterEnvironmentScrubTests(unittest.TestCase):
    """Regression for the Windows SYSTEMROOT deletion (WinError 10106)."""

    def test_mini_adapter_keeps_systemroot_and_drops_canary(self):
        adapter = ROOT / "probes" / "mini" / "adapter.py"
        probe = ("import importlib.util,json,os,sys\n"
                 f"spec=importlib.util.spec_from_file_location('mini_adapter',{str(adapter)!r})\n"
                 "module=importlib.util.module_from_spec(spec)\nspec.loader.exec_module(module)\n"
                 "print(json.dumps(sorted(k.upper() for k in os.environ)))\n")
        env = {"PATH": os.environ.get("PATH", ""), "SystemRoot": r"C:\Windows" if os.name == "nt" else "/",
               "HOME": os.environ.get("TEMP") or tempfile.gettempdir(), "LANG": "C.UTF-8",
               "RMH_FAKE_CANARY": CANARY_UNRELATED, "OPENROUTER_API_KEY": CANARY}
        result = subprocess.run([sys.executable, "-c", probe], env=env,
                                capture_output=True, text=True, timeout=120, check=False)
        self.assertEqual(result.returncode, 0, result.stderr[-2000:])
        keys = json.loads(result.stdout.strip().splitlines()[-1])
        self.assertIn("SYSTEMROOT", keys)
        self.assertIn("PATH", keys)
        self.assertNotIn("RMH_FAKE_CANARY", keys)


@unittest.skipUnless(NODE and Path(NODE).is_absolute(), "absolute Node executable required")
class CanaryRegressionTests(unittest.TestCase):
    def run_canary(self, harness, run_id, actions):
        """Run one canary scenario; return the env dumps read while the workspace still exists."""
        with tempfile.TemporaryDirectory() as tmp, \
                OpenRouterSimulator(actions) as sim, \
                patch.dict(os.environ, {"OPENROUTER_API_KEY": CANARY,
                                        "RMH_FAKE_CANARY": CANARY_UNRELATED}):
            settings = {"task": "Create answer.txt",
                        "initial": {"model": MODEL, "harness": harness},
                        "fallback": {"model": MODEL, "harness": harness},
                        "budget": "1/100", "attempt_cap": "1/1000", "verification_cap": "1/10000",
                        "provider_simulation": {"mode": "openrouter-simulator", "base_url": sim.base_url},
                        "execution_limits": request_limits()}
            run_root = Path(tmp) / "run"
            result = execute(settings, run_id, str(run_root), NODE)
            outputs = json.dumps(result)
            self.assertEqual(result["ledger"]["pending"], 0)
            self.assertTrue(result["verified"])
            # Every provider request: only the dummy credential, never the canary.
            self.assertTrue(sim.requests)
            for request in sim.requests:
                self.assertEqual(request["authorization"], DUMMY_AUTH)
            self.assertNotIn(CANARY, json.dumps(sim.requests))
            self.assertNotIn(CANARY_UNRELATED, json.dumps(sim.requests))
            # Persisted artifacts, ledger database and returned result.
            self.assertEqual(scan_tree(run_root, CANARY), [])
            self.assertEqual(scan_tree(run_root, CANARY_UNRELATED), [])
            self.assertNotIn(CANARY, outputs)
            self.assertNotIn(CANARY_UNRELATED, outputs)
            return [dump.read_text(encoding="utf-8", errors="replace")
                    for dump in run_root.rglob("env.txt")]

    def test_mini_child_environment_has_no_canary(self):
        env_texts = self.run_canary(MINI, "canary-mini", mini_env_dump_actions(MODEL))
        self.assertTrue(env_texts, "mini env dump was not produced")
        for text in env_texts:
            self.assertNotIn("RMH_FAKE_CANARY", text)
            self.assertNotIn(CANARY, text)

    def test_pi_run_has_no_canary_in_requests_or_artifacts(self):
        self.run_canary(PI, "canary-pi", actions_for(PROFILES[MODEL]["canonical_slug"], PI))


class ManifestNotLoadedTests(unittest.TestCase):
    def test_mvp_refuses_manifest_fields_as_settings(self):
        """The operational manifest cannot enable execution by being passed as settings."""
        with tempfile.TemporaryDirectory() as tmp:
            settings = {"task": "Create answer.txt",
                        "initial": {"model": "fixture-cheap", "harness": MINI},
                        "fallback": {"model": "fixture-strong", "harness": PI},
                        "budget": "1", "attempt_cap": "1/4", "verification_cap": "1/100",
                        "execution_enabled": True, "status": "AUTHORIZED"}
            with self.assertRaisesRegex(ValueError, "invalid settings"):
                execute(settings, "manifest-injection", str(Path(tmp) / "run"), NODE)
            self.assertFalse((Path(tmp) / "run").exists())


if __name__ == "__main__":
    unittest.main()
