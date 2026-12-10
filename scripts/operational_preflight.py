"""Offline classifier for the operational preflight manifest.

This module never enables execution. The MVP does not read the manifest, and passing manifest
fields as settings is rejected by execute(). The classifier only reports whether a manifest is
complete enough to be reviewed by a human. Completion alone is not authorization.

Verdicts (fail closed):
- NOT_AUTHORIZED: status, execution_enabled or paid_inference_authorized is not affirmative.
- GAP: authorization is asserted, but a required field, approval record or cap is missing.
- COMPLETE_NOT_EXECUTED: every required field is present. Still not executed by this repository.

Usage: python -m scripts.operational_preflight <manifest.json>   (exit 0 only for COMPLETE_NOT_EXECUTED)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

NOT_AUTHORIZED = "NOT_AUTHORIZED"
GAP = "GAP"
COMPLETE_NOT_EXECUTED = "COMPLETE_NOT_EXECUTED"

# Dotted paths that must be non-empty. Lists must contain at least one item.
REQUIRED_VALUES = (
    "provider.name", "provider.endpoint", "provider.credential_env_var",
    "model.id", "model.snapshot", "model.tariff_source", "model.tariff_checked_at",
    "model.tariffs_per_million_tokens.input", "model.tariffs_per_million_tokens.cached_input",
    "model.tariffs_per_million_tokens.output",
    "limits.per_attempt_usd", "limits.total_usd", "limits.max_input_tokens_per_call",
    "limits.max_output_tokens_per_call", "limits.timeout_seconds", "limits.max_concurrency",
    "limits.max_attempts_per_task",
    "task_set.manifest", "task_set.revision_or_digest", "task_set.task_ids",
    "isolation.runner", "isolation.image_digests", "isolation.network_allowlist",
    "isolation.independent_verifier", "isolation.artifact_retention",
    "isolation.kill_and_timeout_evidence",
    "approval.maintainer", "approval.record", "approved_at_placeholder",
)
# approved_at lives under approval; the placeholder above is resolved in _lookup.
REQUIRED_TRUE = ("limits.provider_enforced_total_cap",)


def _lookup(manifest: dict, dotted: str):
    if dotted == "approved_at_placeholder":
        dotted = "approval.approved_at"
    value = manifest
    for part in dotted.split("."):
        if not isinstance(value, dict) or part not in value:
            return None
        value = value[part]
    return value


def _present(value) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (list, dict)):
        return len(value) > 0
    return True


def evaluate(manifest: dict) -> dict:
    """Classify a manifest. Never raises on well-formed JSON objects; never authorizes execution."""
    if not isinstance(manifest, dict):
        raise TypeError("preflight manifest must be a JSON object")
    reasons = []
    if manifest.get("status") != "AUTHORIZED":
        reasons.append(f"status is {manifest.get('status')!r}, not 'AUTHORIZED'")
    if manifest.get("execution_enabled") is not True:
        reasons.append("execution_enabled is not true")
    if _lookup(manifest, "approval.paid_inference_authorized") is not True:
        reasons.append("approval.paid_inference_authorized is not true")
    if reasons:
        return {"verdict": NOT_AUTHORIZED, "reasons": reasons, "missing": []}
    missing = [path for path in REQUIRED_VALUES if not _present(_lookup(manifest, path))]
    missing += [path for path in REQUIRED_TRUE if _lookup(manifest, path) is not True]
    if missing:
        return {"verdict": GAP, "reasons": ["required field(s) missing or not affirmative"],
                "missing": missing}
    return {"verdict": COMPLETE_NOT_EXECUTED,
            "reasons": ["manifest complete; this repository still does not execute paid inference"],
            "missing": []}


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: python -m scripts.operational_preflight <manifest.json>", file=sys.stderr)
        return 64
    try:
        manifest = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        # Unreadable or malformed manifest: fail closed with the same exit status as NOT_AUTHORIZED.
        print(json.dumps({"verdict": NOT_AUTHORIZED, "reasons": [f"unreadable manifest: {error.__class__.__name__}"],
                          "missing": []}, indent=2), file=sys.stdout)
        return 2
    if not isinstance(manifest, dict):
        print(json.dumps({"verdict": NOT_AUTHORIZED, "reasons": ["manifest is not a JSON object"],
                          "missing": []}, indent=2), file=sys.stdout)
        return 2
    result = evaluate(manifest)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["verdict"] == COMPLETE_NOT_EXECUTED else 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
