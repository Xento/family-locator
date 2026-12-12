"""Validate and resolve administrator-supplied OwnTracks configuration overlays."""
from __future__ import annotations

import hashlib
import json
import re
from typing import Any

MAX_JSON = 16384
# These settings are owned by Family Locator or can disable its connection/security.
PROTECTED = frozenset(k.casefold() for k in (
    "_type", "mode", "url", "host", "port", "username", "password", "auth",
    "deviceId", "tid", "encryptionKey", "cmd", "remoteConfiguration",
    "allowRemoteLocation", "monitoring", "locatorInterval", "locatorDisplacement",
    "moveModeLocatorInterval", "waypoints", "adapt", "downgrade",
    "ignoreStaleLocations", "ignoreInaccurateLocations", "extendedData",
    "pubExtendedData", "tls", "tlsAllowInvalidCerts", "allowInvalidCerts",
    "tlsCaCrt", "tlsClientCrt", "tlsClientCrtPassword", "pubTopicBase",
    "clientpkcs", "passphrase", "allowinvalidcerts",
    "allowConfigurationByURIAndConfigFile", "allowIntentControl", "intentAuthKey",
    "locked", "cleanSession", "clientId", "ws", "mqttProtocolLevel",
))
SCOPES = frozenset(("common", "ios", "android", "members"))
KEY = re.compile(r"^[A-Za-z][A-Za-z0-9_]{0,79}$")
HEADER = re.compile(r"^[!#$%&'*+.^_`|~0-9A-Za-z-]+$")


def _pairs(pairs):
    out = {}
    seen = set()
    for key, value in pairs:
        if key.casefold() in seen:
            raise ValueError("Duplicate configuration key")
        seen.add(key.casefold())
        out[key] = value
    return out


def _constant(_value):
    raise ValueError("Non-finite JSON value")


def _headers(value: Any) -> None:
    if not isinstance(value, str) or len(value) > 8192:
        raise ValueError("httpHeaders must be a string")
    names = set()
    for line in value.split("\n"):
        if not line:
            continue
        name, sep, contents = line.partition(":")
        if not sep or not HEADER.fullmatch(name) or any(ord(c) < 32 or ord(c) == 127 for c in contents):
            raise ValueError("Invalid HTTP header")
        lower = name.lower()
        if lower in names or lower in {"host", "content-length", "transfer-encoding", "connection", "content-type", "expect", "upgrade", "proxy-authorization", "te", "trailer"}:
            raise ValueError("Duplicate or reserved HTTP header")
        names.add(lower)


def _overlay(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("An overlay must be a JSON object")
    for key, item in value.items():
        if not KEY.fullmatch(key) or key.casefold() in PROTECTED:
            raise ValueError("Reserved or invalid OwnTracks setting")
        if key.casefold() == "httpheaders":
            if key != "httpHeaders":
                raise ValueError("Use exact OwnTracks key spelling")
            _headers(item)
        elif type(item) not in (str, bool, int, float):
            raise ValueError("OwnTracks extra settings must be scalar JSON values")
        elif type(item) is float and not (-1e100 < item < 1e100):
            raise ValueError("Non-finite or excessive number")
        elif type(item) is int and abs(item) > 2**53 - 1:
            raise ValueError("Excessive number")
    return value


def parse_custom_config(raw: str) -> dict[str, Any]:
    """Accept a flat common overlay or an object containing named scopes."""
    if not isinstance(raw, str) or len(raw.encode("utf-8")) > MAX_JSON:
        raise ValueError("Configuration is too large")
    if not raw.strip():
        return {}
    data = json.loads(raw, object_pairs_hook=_pairs, parse_constant=_constant)
    if not isinstance(data, dict):
        raise ValueError("Configuration must be a JSON object")
    if not (SCOPES & data.keys()):
        return {"common": _overlay(data)}
    if data.keys() - SCOPES:
        raise ValueError("Do not mix scoped and flat settings")
    out = {k: _overlay(v) for k, v in data.items() if k != "members"}
    members = data.get("members", {})
    if not isinstance(members, dict):
        raise ValueError("members must be a JSON object")
    out["members"] = {}
    for mid, value in members.items():
        if not re.fullmatch(r"[a-z0-9_]{1,100}", mid):
            raise ValueError("Invalid member ID")
        out["members"][mid] = _overlay(value)
    return out


def resolve_custom_config(raw: str, member: str, platform: str | None) -> dict[str, Any]:
    scopes = parse_custom_config(raw)
    result = dict(scopes.get("common", {}))
    if platform in ("ios", "android"):
        result.update(scopes.get(platform, {}))
    result.update(scopes.get("members", {}).get(member, {}))
    if platform != "ios":
        result.pop("httpHeaders", None)
    return result


def custom_revision(config: dict[str, Any], revision: int) -> str:
    payload = json.dumps([revision, config], sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(payload.encode()).hexdigest()


def fresh_custom_report(msg: dict[str, Any], now: int, last: dict[str, Any] | None,
                        max_age: int) -> bool:
    """An independent freshness check; does not depend on adaptive tracking."""
    try:
        tst = int(msg.get("tst") or 0)
    except (ValueError, TypeError, OverflowError):
        return False
    return -30 <= now - tst < max_age and (last is None or tst >= last["tst"])
