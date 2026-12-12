"""Custom OwnTracks overlays and security boundaries."""
import pytest

from custom_components.family_locator.custom_config import (
    parse_custom_config, resolve_custom_config, custom_revision,
)


def test_scoped_overlay_and_ios_headers():
    raw = r'{"common":{"positions":10},"ios":{"httpHeaders":"Cookie:session=example\nX-Test:yes"},"android":{"positions":20},"members":{"phone1":{"positions":30}}}'
    assert resolve_custom_config(raw, "phone1", "ios") == {
        "positions": 30, "httpHeaders": "Cookie:session=example\nX-Test:yes"
    }
    assert resolve_custom_config(raw, "phone2", "android") == {"positions": 20}
    assert resolve_custom_config(raw, "phone2", None) == {"positions": 10}


def test_flat_overlay_and_explicit_header_reset():
    assert resolve_custom_config('{"httpHeaders":"","positions":5}', "a", "ios") == {
        "httpHeaders": "", "positions": 5
    }
    assert resolve_custom_config('{"httpHeaders":"X-Test:yes"}', "a", "android") == {}
    assert parse_custom_config(" ") == {}


@pytest.mark.parametrize("raw", [
    '{"url":"https://example.invalid"}',
    '{"common":{"MODE":3}}',
    '{"members":{"a":{"encryptionKey":"x"}}}',
    '{"android":{"remoteConfiguration":false}}',
    '{"monitoring":2}',
    '{"locatorInterval":10}',
    '{"waypoints":[]}',
    '{"httpHeaders":{}}',
    r'{"httpHeaders":"Host:other"}',
    r'{"httpHeaders":"X:one\r\nY:two"}',
    r'{"httpHeaders":"X:one\nx:two"}',
    '{"positions":NaN}',
    '{"positions":1e999}',
    '{"positions":1,"positions":2}',
    '{"common":{},"positions":5}',
    '{"members":{"../a":{}}}',
])
def test_reject_invalid_or_protected(raw):
    with pytest.raises(ValueError):
        parse_custom_config(raw)


def test_revision_stable_and_resend():
    assert custom_revision({"a": 1, "b": 2}, 1) == custom_revision({"b": 2, "a": 1}, 1)
    assert custom_revision({"a": 1}, 1) != custom_revision({"a": 1}, 2)


def test_custom_report_freshness():
    from custom_components.family_locator.custom_config import fresh_custom_report

    assert fresh_custom_report({"tst": 1000}, 1000, {"tst": 1000}, 300)
    assert not fresh_custom_report({"tst": 999}, 1000, {"tst": 1000}, 300)
    assert not fresh_custom_report({"tst": 700}, 1000, None, 300)
    assert not fresh_custom_report({"tst": 1031}, 1000, None, 300)
    assert not fresh_custom_report({"tst": "bad"}, 1000, None, 300)
