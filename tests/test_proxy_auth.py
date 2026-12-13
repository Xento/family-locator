"""Proxy auth validation and platform-specific configuration."""
import pytest

from custom_components.family_locator.proxy_auth import (
    validate_auth, resolve_auth, auth_config, merge_proxy_auth, require_https,
)

URL = "https://example.invalid/api/webhook/test"


def test_basic_both_platforms():
    p = validate_auth({"mode": "basic", "username": "proxy", "password": "example"})
    for platform in ("ios", "android"):
        cfg = auth_config(p, "dad", platform)
        assert cfg["auth"] is True
        assert cfg["username"] == "proxy"
        assert cfg["password"] == "example"
    assert auth_config(p, "dad", "ios")["httpHeaders"] == ""


def test_headers_and_priority():
    p = validate_auth({"mode": "headers", "headers": "Cookie: session=example\nX-Test:yes"})
    cfg = merge_proxy_auth({"httpHeaders": "X-Old:yes", "positions": 5}, p, "dad", "ios", URL)
    assert cfg == {"auth": False, "username": "dad", "password": "", "httpHeaders": p["headers"], "positions": 5}
    with pytest.raises(ValueError):
        auth_config(p, "dad", "android")


def test_certificate_manual_android_only():
    p = validate_auth({"mode": "mtls"})
    assert auth_config(p, "dad", "android") == {"auth": False, "username": "dad", "password": ""}
    with pytest.raises(ValueError):
        auth_config(p, "dad", "ios")


def test_member_override_and_none():
    p = resolve_auth({"mode": "basic", "username": "proxy", "password": "example"},
                     '{"dad":{"mode":"none"}}', "dad")
    assert auth_config(p, "dad", "ios") == {"auth": False, "username": "dad", "password": "", "httpHeaders": ""}


@pytest.mark.parametrize("p", [
    {"mode": "basic", "username": "a:b", "password": "x"},
    {"mode": "basic", "username": "a", "password": ""},
    {"mode": "headers", "headers": "Host:invalid"},
    {"mode": "headers", "headers": "X:one\r\nY:two"},
    {"mode": "bad"},
    {"mode": "mtls", "private_key": "x"},
])
def test_bad_profiles(p):
    with pytest.raises(ValueError):
        validate_auth(p)


@pytest.mark.parametrize("url", ["http://example.invalid", "https://u:p@example.invalid", "https:///path"])
def test_https(url):
    with pytest.raises(ValueError):
        require_https(url)


def test_legacy_headers_setup_and_no_http():
    p = validate_auth({"mode": "unchanged"})
    assert merge_proxy_auth({"httpHeaders": "X:yes"}, p, "dad", "ios", URL) == {"httpHeaders": "X:yes"}
    with pytest.raises(ValueError):
        merge_proxy_auth({"httpHeaders": "X:yes"}, p, "dad", "ios", "http://example.invalid")
