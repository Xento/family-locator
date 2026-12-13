"""Follow reconciliation preserves manual regions and deletes only by exact rid."""
from custom_components.family_locator.follow import FOLLOW_TST, FollowSync, follow_plan


def wp(rid, name="+follow", radius=100, tst=1000):
    return {"_type": "waypoint", "rid": rid, "desc": name, "lat": 51.0,
            "lon": 7.0, "rad": radius, "tst": tst}


def initial():
    return wp("unused", tst=FOLLOW_TST)


def test_empty_inventory_creates_one():
    changes = follow_plan([wp("home", "Home")], initial())
    assert len(changes) == 1
    assert changes[0]["desc"] == "+follow"
    assert changes[0]["rid"] != "home"
    assert changes[0]["rad"] == 100


def test_manual_follow_is_preserved_including_dynamic_radius():
    assert follow_plan([wp("manual", "+15follow", radius=260)], initial()) == []


def test_duplicates_removed_by_rid_only():
    changes = follow_plan([wp("home", "Home"), wp("manual", "+15follow"),
                           wp("managed", tst=FOLLOW_TST), wp("other", "Other")], initial())
    assert changes == [{"_type": "waypoint", "desc": "+follow", "rid": "managed",
                        "lat": 91, "lon": 0, "rad": 0, "tst": FOLLOW_TST}]


def test_broken_region_repaired_without_new_identity():
    changes = follow_plan([wp("manual", radius=0)], initial())
    assert len(changes) == 2
    assert changes[0]["lat"] == 91
    assert changes[1]["rid"] == "manual"
    assert changes[1]["tst"] == 1000
    assert changes[1]["rad"] == 100


def test_invalid_or_ambiguous_inventory_is_not_modified():
    assert follow_plan(None, initial()) is None
    assert follow_plan([{"_type": "waypoint", "desc": "+follow"}], initial()) is None
    assert follow_plan([wp("same", "Home"), wp("same")], initial()) is None


def test_unrelated_names_are_not_removed():
    changes = follow_plan([wp("other", "+follow-test"), wp("manual")], initial())
    assert changes == []


def test_query_then_update_then_verify():
    sync = FollowSync()
    assert sync.receive([], initial(), 0) is None  # unsolicited inventory
    assert sync.request(100)["action"] == "waypoints"
    assert sync.request(110) is None
    cmd = sync.receive([], initial(), 120)
    assert cmd["action"] == "setWaypoints"
    assert sync.state == "verifying"
    assert sync.request(149) is None
    assert sync.request(150)["action"] == "waypoints"
    assert sync.receive([cmd["waypoints"]["waypoints"][0]], initial(), 160) is None
    assert sync.state == "confirmed"


def test_timeout_never_blindly_creates_a_region():
    sync = FollowSync()
    sync.request(0)
    assert sync.request(600) is None
    assert sync.state == "unconfirmed"
    assert sync.request(900)["action"] == "waypoints"
