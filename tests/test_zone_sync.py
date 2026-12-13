from custom_components.family_locator.zone_sync import zone_plan


def zone(name="Home", radius=100, **extra):
    return dict(_type="waypoint", desc=name, lat=50, lon=10, rad=radius,
                tst=1700000001, **extra)


def test_create_update_remove_and_verify():
    ledger = {}
    desired = {"1700000001": zone()}
    created, = zone_plan([], desired, ledger)
    assert zone_plan([created], desired, ledger) == []
    updated, = zone_plan([created], {"1700000001": zone("Renamed", 200)}, ledger)
    assert updated["rid"] == created["rid"]
    assert updated["rad"] == 200
    removed, = zone_plan([updated], {}, ledger)
    assert removed["rid"] == created["rid"] and removed["lat"] == 91
    assert zone_plan([], {}, ledger) == [] and not ledger


def test_private_region_and_legacy_adoption():
    original = zone(rid="original")
    ledger = {}
    assert zone_plan([original], {}, ledger) == [] and not ledger
    assert zone_plan([original], {"1700000001": zone()}, ledger) == []
    assert ledger == {"1700000001": "original"}
    ledger = {}
    assert zone_plan([zone(radius=20, rid="private")], {"1700000001": zone()}, ledger) == []
    assert not ledger
    assert zone_plan([{"desc": "invalid"}], {}, ledger) is None
