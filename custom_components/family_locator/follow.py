"""Reconcile iOS Follow regions from an actual device waypoint inventory.

OwnTracks iOS matches updates/deletions by rid. A coordinate outside the valid
range removes exactly that region (Settings.m changesSetWaypoints). Never use
clearWaypoints. Dynamic Follow radii are owned by the phone, not the server.
"""
from __future__ import annotations

import math
import re
import secrets
from typing import Any

FOLLOW_TST = 1_720_000_001
FOLLOW_NAME = re.compile(r"\+(?:[1-9][0-9]*)?follow\Z")
CHECK_INTERVAL = 6 * 3600
RETRY_INTERVAL = 300
RESPONSE_TIMEOUT = 600
VERIFY_DELAY = 30


def is_follow(name: Any) -> bool:
    return isinstance(name, str) and FOLLOW_NAME.fullmatch(name) is not None


def _number(value: Any) -> bool:
    return type(value) in (int, float) and abs(value) <= 1e15 and math.isfinite(value)


def _valid_position(point: dict[str, Any]) -> bool:
    return (_number(point.get("lat")) and _number(point.get("lon"))
            and -90 <= point["lat"] <= 90 and -180 <= point["lon"] <= 180)


def follow_plan(inventory: Any, initial: dict[str, Any]) -> list[dict[str, Any]] | None:
    """Return changes, [] if verified, or None if inventory is unsafe to edit.

    Preserve a working manual region, including its custom time window, radius
    and current center. Remove only precisely identified redundant Follow regions.
    """
    if not isinstance(inventory, list) or len(inventory) > 500 or not _valid_position(initial):
        return None
    ids: set[str] = set()
    timestamps: set[int] = set()
    follows = []
    for wp in inventory:
        if (not isinstance(wp, dict) or wp.get("_type") != "waypoint"
                or not isinstance(wp.get("desc"), str)
                or not isinstance(wp.get("rid"), str) or not wp["rid"]
                or len(wp["rid"]) > 128 or wp["rid"] in ids
                or not _number(wp.get("tst"))):
            return None
        ids.add(wp["rid"])
        timestamps.add(int(wp["tst"]))
        if is_follow(wp["desc"]):
            follows.append(wp)
    if not follows:
        new = dict(initial)
        # Explicit ID that cannot collide with any reported region.
        rid = secrets.token_hex(3)
        while rid in ids:
            rid = secrets.token_hex(3)
        new["rid"] = rid
        while int(new["tst"]) in timestamps:
            new["tst"] += 1
        return [new]

    def working(wp):
        return _valid_position(wp) and _number(wp.get("rad")) and wp["rad"] > 0

    # Prefer a working region, then a custom follow window, then a manually
    # created region over the old integration-generated timestamp. Stable tie-break.
    keep = min(follows, key=lambda wp: (
        not working(wp), wp["desc"] == "+follow", wp["tst"] == FOLLOW_TST,
        wp["tst"], wp["rid"],
    ))

    def remove(wp):
        return {"_type": "waypoint", "desc": wp["desc"], "tst": wp["tst"],
                "rid": wp["rid"], "lat": 91, "lon": 0, "rad": 0}

    changes = [remove(wp) for wp in follows if wp is not keep]
    if not working(keep):
        # Existing active Follow regions ignore position/radius updates on iOS.
        # Repair a broken one explicitly, keeping the identity and name.
        changes.extend([remove(keep), {**initial, "desc": keep["desc"],
                                       "tst": keep["tst"], "rid": keep["rid"]}])
    return changes


class FollowSync:
    """One bounded inventory request at a time; verify changes before success."""

    def __init__(self):
        self.requested: float | None = None
        self.next_check = 0.0
        self.state = "pending"
        self.attempts = 0

    def request(self, now: float) -> dict[str, Any] | None:
        if self.requested is not None:
            if now - self.requested < RESPONSE_TIMEOUT:
                return None
            self.requested = None
            self.state = "unconfirmed"
            self.next_check = now + RETRY_INTERVAL
        if now < self.next_check:
            return None
        self.requested = now
        self.state = "checking"
        return {"_type": "cmd", "action": "waypoints"}

    def receive(self, inventory: Any, initial: dict[str, Any], now: float, planner=follow_plan) -> dict[str, Any] | None:
        if self.requested is None or now - self.requested >= RESPONSE_TIMEOUT:
            return None
        self.requested = None
        changes = planner(inventory, initial)
        if changes is None:
            self.state = "unconfirmed"
            self.next_check = now + RETRY_INTERVAL
            return None
        if not changes:
            self.state = "confirmed"
            self.attempts = 0
            self.next_check = now + CHECK_INTERVAL
            return None
        if self.attempts >= 3:
            self.state = "unconfirmed"
            self.attempts = 0
            self.next_check = now + CHECK_INTERVAL
            return None
        self.attempts += 1
        self.state = "verifying"
        self.next_check = now + VERIFY_DELAY
        return {"_type": "cmd", "action": "setWaypoints",
                "waypoints": {"_type": "waypoints", "waypoints": changes}}
