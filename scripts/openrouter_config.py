"""Fail-closed OpenRouter configuration for loopback SDK simulations only."""
from __future__ import annotations

import ipaddress
import json
from pathlib import Path
from urllib.parse import urlsplit

PROFILE_PATH = Path(__file__).resolve().parents[1] / "data" / "openrouter-profiles-2026-12-10.json"
PROFILES = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))["models"]
SIMULATOR_MODE = "openrouter-simulator"


def simulator_url(value: object) -> str:
    """Accept only a plain HTTP URL to a numeric loopback address and /api/v1."""
    if not isinstance(value, str):
        raise TypeError("OpenRouter simulator URL must be loopback")
    try:
        parsed = urlsplit(value)
        address = ipaddress.ip_address(parsed.hostname or "")
        port = parsed.port
    except (ValueError, TypeError):
        raise ValueError("OpenRouter simulator URL must be loopback") from None
    if (parsed.scheme != "http" or not address.is_loopback or port is None
            or not 1 <= port <= 65535 or parsed.path != "/api/v1"
            or parsed.username is not None or parsed.password is not None
            or parsed.query or parsed.fragment):
        raise ValueError("OpenRouter simulator URL must be loopback")
    return value


def model_profile(model: object) -> dict:
    if not isinstance(model, str) or model not in PROFILES:
        raise ValueError("unapproved OpenRouter model profile")
    return PROFILES[model]


def provider_routing(upstream: str) -> dict:
    """Exact-provider routing; no router fallback, model selection, or plugins."""
    if not isinstance(upstream, str) or upstream not in {p["upstream"] for p in PROFILES.values()}:
        raise ValueError("unapproved OpenRouter upstream")
    return {
        "order": [upstream],
        "only": [upstream],
        "allow_fallbacks": False,
        "require_parameters": True,
        "data_collection": "deny",
    }
