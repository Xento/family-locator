"""Live watcher leases are independent and expire without a browser."""
from custom_components.family_locator.live import LiveLeases
import pytest


def test_independent_watchers():
    leases = LiveLeases()
    leases.renew("dad", "a", "tab1", 0)
    leases.renew("dad", "b", "tab2", 20)
    leases.stop("dad", "a", "tab1")
    assert leases.active("dad", 89)
    assert not leases.active("dad", 110)
    assert leases.prune(110) == {"dad"}


def test_renewal_and_expiry():
    leases = LiveLeases()
    leases.renew("dad", "a", "tab1", 0)
    leases.renew("dad", "a", "tab1", 25)
    assert leases.active("dad", 114)
    assert not leases.active("dad", 115)


def test_user_cannot_stop_other_lease():
    leases = LiveLeases()
    leases.renew("dad", "a", "tab1", 0)
    leases.stop("dad", "b", "tab1")
    assert leases.active("dad", 30)


def test_removed_member_and_limit():
    leases = LiveLeases()
    for i in range(16):
        leases.renew("dad", "a", str(i), 0)
    with pytest.raises(ValueError):
        leases.renew("dad", "a", "overflow", 0)
    leases.remove("dad")
    assert not leases.active("dad", 1)


def test_renew_does_not_discard_other_members_expiry():
    leases = LiveLeases()
    leases.renew("dad", "a", "tab1", 0)
    leases.renew("mom", "a", "tab2", 100)
    assert leases.prune(100) == {"dad"}
    assert leases.active("mom", 100)


def test_unknown_stop_is_noop():
    leases = LiveLeases()
    leases.renew("dad", "a", "tab1", 0)
    assert not leases.stop("dad", "b", "tab1")
    assert leases.stop("dad", "a", "tab1")
