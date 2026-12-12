"""Configurable OwnTracks slow-motion triggers."""
from custom_components.family_locator.hub import _owntracks_moving, _fresh_event


def fix(t=1000, north=0, **extra):
    return {"tst": t, "lat": 48 + north / 111200, "lon": 11, "acc": 10, **extra}


def test_defaults_preserve_existing_behavior():
    assert not _owntracks_moving(fix(trig="C"), None)
    assert not _owntracks_moving(fix(1060, 100), fix())
    assert not _owntracks_moving(fix(motionactivities=["walking"]), None)


def test_follow_switch():
    assert _owntracks_moving(fix(trig="C"), None, {"tracking_follow": True})
    assert not _owntracks_moving(fix(trig="C"), None, {"tracking_follow": False})


def test_activity_switch():
    o = {"tracking_activity": True}
    assert _owntracks_moving(fix(motionactivities=["walking"]), None, o)
    assert not _owntracks_moving(fix(motionactivities=["walking", "stationary"]), None, o)
    assert not _owntracks_moving(fix(motionactivities=["walking"], acc=80), None, o)


def test_displacement_threshold_and_jitter():
    o = {"tracking_displacement": True, "tracking_min_distance": 60}
    assert _owntracks_moving(fix(1060, 80), fix(), o)
    assert not _owntracks_moving(fix(1060, 35), fix(), o)
    assert not _owntracks_moving(fix(1060, 120, acc=70), fix(acc=70), o)
    assert not _owntracks_moving(fix(1060, 80), fix(), {**o, "tracking_min_distance": 100})


def test_accuracy_limit():
    o = {"tracking_follow": True, "tracking_max_accuracy": 30}
    assert not _owntracks_moving(fix(trig="C", acc=40), None, o)
    assert not _owntracks_moving(fix(trig="C", acc=None), None, o)
    assert _owntracks_moving(fix(trig="C", acc=20), None, o)


def test_late_and_out_of_order():
    o = {"tracking_follow": True, "tracking_displacement": True}
    assert not _owntracks_moving(fix(trig="C", backfilled=1), None, o)
    assert not _owntracks_moving(fix(900, trig="C"), fix(), o)
    assert not _owntracks_moving(fix(2000, 100), fix(), o)


def test_no_cross_source_displacement():
    o = {"tracking_displacement": True}
    assert not _owntracks_moving(fix(1060, 100), fix(trig="findmy"), o)
    assert not _owntracks_moving(fix(1060, 100, trig="tracker"), fix(), o)


def test_fresh_zone_exit():
    assert _fresh_event({"tst": 1000}, 1000, fix())
    assert not _fresh_event({"tst": 999}, 1000, fix())
    assert not _fresh_event({"tst": 500}, 1000, None)
    assert not _fresh_event({"tst": 1100}, 1000, None)
    assert not _fresh_event({"tst": "bad"}, 1000, None)
