"""Explicit reverse-proxy authentication, separate from generic OwnTracks overrides."""
from __future__ import annotations

import json
import re
from urllib.parse import urlsplit
from typing import Any

from .custom_config import _headers, _pairs

AUTH_MODES = ("unchanged", "none", "basic", "headers", "mtls")
AUTH_KEYS = frozenset(("mode", "username", "password", "headers"))


def validate_auth(profile: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(profile, dict) or profile.keys() - AUTH_KEYS:
        raise ValueError("Invalid authentication profile")
    mode = profile.get("mode")
    if mode not in AUTH_MODES:
        raise ValueError("Invalid authentication mode")
    user, password, headers = (profile.get(k, "") for k in ("username", "password", "headers"))
    for value in (user, password):
        if not isinstance(value, str) or len(value) > 1024 or any(ord(c) < 32 or ord(c) == 127 for c in value):
            raise ValueError("Invalid Basic Auth credential")
    _headers(headers)
    if mode == "basic" and (not user or ":" in user or not password):
        raise ValueError("Basic Auth requires username and password")
    if mode == "headers" and not headers.strip():
        raise ValueError("Header authentication requires headers")
    return {"mode": mode, "username": user if mode == "basic" else "",
            "password": password if mode == "basic" else "",
            "headers": headers if mode == "headers" else ""}


def parse_members(raw: str) -> dict[str, dict[str, Any]]:
    if not isinstance(raw, str) or len(raw.encode("utf-8")) > 16384:
        raise ValueError("Invalid member authentication profiles")
    if not raw.strip():
        return {}
    values = json.loads(raw, object_pairs_hook=_pairs)
    if not isinstance(values, dict):
        raise ValueError("Expected member profile object")
    out = {}
    for mid, profile in values.items():
        if not re.fullmatch(r"[a-z0-9_]{1,100}", mid):
            raise ValueError("Invalid member ID")
        out[mid] = validate_auth(profile)
    return out


def resolve_auth(default, members, mid):
    return parse_members(members).get(mid, validate_auth(default))


def require_https(url: str) -> None:
    parts = urlsplit(url)
    if parts.scheme.lower() != "https" or not parts.hostname or parts.username is not None or parts.password is not None:
        raise ValueError("Proxy authentication requires HTTPS without URL credentials")


def auth_config(profile, mid, platform):
    """Return client settings; certificate material and selection stay on Android."""
    mode = profile["mode"]
    if mode == "unchanged":
        return {}
    if mode == "headers" and platform != "ios":
        raise ValueError("Header authentication requires iOS")
    if mode == "mtls" and platform != "android":
        raise ValueError("Client certificate authentication requires Android")
    if mode == "basic":
        out = {"auth": True, "username": profile["username"], "password": profile["password"]}
        if platform == "ios":
            out["httpHeaders"] = ""
        return out
    out = {"auth": False, "username": mid, "password": ""}
    if platform == "ios":
        out["httpHeaders"] = profile["headers"] if mode == "headers" else ""
    return out


def merge_proxy_auth(custom, profile, mid, platform, url):
    """Dedicated authentication wins over legacy httpHeaders when selected."""
    out = dict(custom)
    if profile["mode"] != "unchanged":
        require_https(url)
        out.pop("httpHeaders", None)
        out.update(auth_config(profile, mid, platform))
    elif out.get("httpHeaders"):
        require_https(url)
    return out
