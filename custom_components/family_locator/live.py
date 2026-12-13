"""Ephemeral, independent viewer leases. No persistent viewer identifiers."""
from __future__ import annotations


class LiveLeases:
    def __init__(self, ttl: int = 90):
        self.ttl = ttl
        self.entries: dict[tuple[str, str, str], float] = {}

    def renew(self, member: str, user: str, session: str, now: float) -> None:
        key = (member, user, session)
        if self.entries.get(key, 0) <= now and sum(
            k[:2] == key[:2] and until > now for k, until in self.entries.items()
        ) >= 16:
            raise ValueError("Too many live sessions")
        self.entries[key] = now + self.ttl

    def stop(self, member: str, user: str, session: str) -> bool:
        return self.entries.pop((member, user, session), None) is not None

    def active(self, member: str, now: float) -> bool:
        return any(k[0] == member and until > now for k, until in self.entries.items())

    def prune(self, now: float) -> set[str]:
        expired = {k[0] for k, until in self.entries.items() if until <= now}
        self.entries = {k: v for k, v in self.entries.items() if v > now}
        return expired

    def remove(self, member: str) -> None:
        self.entries = {k: v for k, v in self.entries.items() if k[0] != member}
