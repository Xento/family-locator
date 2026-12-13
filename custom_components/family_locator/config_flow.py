"""Setup wizard for Family Locator."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.network import NoURLAvailableError, get_url
from homeassistant.helpers.selector import TextSelector, TextSelectorConfig, SelectSelector, SelectSelectorConfig
from .proxy_auth import validate_auth, parse_members

from .custom_config import parse_custom_config

from .const import (
    CONF_CRASH_CHECK,
    CONF_OWNTRACKS_CUSTOM,
    CONF_OWNTRACKS_CUSTOM_REMOTE,
    CONF_OWNTRACKS_CUSTOM_REVISION,
    CONF_PROXY_AUTH_MODE,
    CONF_PROXY_AUTH_USER,
    CONF_PROXY_AUTH_PASSWORD,
    CONF_PROXY_AUTH_HEADERS,
    CONF_PROXY_AUTH_MEMBERS,
    CONF_PROXY_AUTH_REMOTE,
    CONF_MOVE_SPEED_MPH,
    CONF_RETENTION_DAYS,
    DEFAULT_CRASH_CHECK,
    DEFAULT_MOVE_SPEED_MPH,
    DEFAULT_RETENTION_DAYS,
    DOMAIN,
    TRACKING_DEFAULTS,
    TRACKING_RANGES,
)


def remote_access(hass: HomeAssistant) -> str | None:
    """How phones will reach this Home Assistant, or None if they can't."""
    try:
        from homeassistant.components import cloud  # noqa: PLC0415

        if "cloud" in hass.config.components and cloud.async_active_subscription(hass):
            return "Home Assistant Cloud (Nabu Casa)"
    except Exception:  # noqa: BLE001
        pass
    try:
        url = get_url(hass, allow_internal=False, allow_ip=False, require_ssl=True, prefer_external=True)
    except NoURLAvailableError:
        return None
    return url


REMOTE_ACCESS_GUIDE = "https://github.com/hurrell87/family-locator/blob/main/docs/remote-access.md"


class FamilyLocatorConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        via = remote_access(self.hass)
        if via is None:
            return self.async_abort(
                reason="no_remote_access",
                description_placeholders={"guide_url": REMOTE_ACCESS_GUIDE},
            )
        if user_input is not None:
            return self.async_create_entry(title="Family Locator", data={})
        return self.async_show_form(step_id="user", description_placeholders={"via": via})

    @staticmethod
    @callback
    def async_get_options_flow(entry: ConfigEntry) -> OptionsFlow:
        return FamilyLocatorOptions()


class FamilyLocatorOptions(OptionsFlow):
    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors = {}
        if user_input is not None:
            try:
                parse_custom_config(user_input.get(CONF_OWNTRACKS_CUSTOM, ""))
            except (ValueError, RecursionError, UnicodeError):
                errors[CONF_OWNTRACKS_CUSTOM] = "invalid_owntracks_custom"
            try:
                profile = validate_auth({
                    "mode": user_input.get(CONF_PROXY_AUTH_MODE, "unchanged"),
                    "username": user_input.get(CONF_PROXY_AUTH_USER, ""),
                    "password": user_input.get(CONF_PROXY_AUTH_PASSWORD, ""),
                    "headers": user_input.get(CONF_PROXY_AUTH_HEADERS, ""),
                })
                parse_members(user_input.get(CONF_PROXY_AUTH_MEMBERS, ""))
            except (ValueError, RecursionError, UnicodeError):
                errors[CONF_PROXY_AUTH_MODE] = "invalid_proxy_auth"
            if not errors:
                return self.async_create_entry(data={
                    **self.config_entry.options, **user_input,
                    CONF_PROXY_AUTH_USER: profile["username"],
                    CONF_PROXY_AUTH_PASSWORD: profile["password"],
                    CONF_PROXY_AUTH_HEADERS: profile["headers"],
                })
        o = user_input if user_input is not None else self.config_entry.options
        return self.async_show_form(
            step_id="init",
            errors=errors,
            data_schema=vol.Schema({
                vol.Required(CONF_RETENTION_DAYS, default=o.get(CONF_RETENTION_DAYS, DEFAULT_RETENTION_DAYS)):
                    vol.All(vol.Coerce(int), vol.Range(min=1, max=3650)),
                vol.Required(CONF_MOVE_SPEED_MPH, default=o.get(CONF_MOVE_SPEED_MPH, DEFAULT_MOVE_SPEED_MPH)):
                    vol.All(vol.Coerce(int), vol.Range(min=3, max=60)),
                vol.Required(CONF_CRASH_CHECK, default=o.get(CONF_CRASH_CHECK, DEFAULT_CRASH_CHECK)): bool,
                vol.Required(CONF_PROXY_AUTH_MODE, default=o.get(CONF_PROXY_AUTH_MODE, "unchanged")):
                    SelectSelector(SelectSelectorConfig(
                        options=["unchanged", "none", "basic", "headers", "mtls"],
                        translation_key="proxy_auth_mode",
                    )),
                vol.Optional(CONF_PROXY_AUTH_USER, default=o.get(CONF_PROXY_AUTH_USER, "")): str,
                vol.Optional(CONF_PROXY_AUTH_PASSWORD, default=o.get(CONF_PROXY_AUTH_PASSWORD, "")):
                    TextSelector(TextSelectorConfig(type="password")),
                vol.Optional(CONF_PROXY_AUTH_HEADERS, default=o.get(CONF_PROXY_AUTH_HEADERS, "")):
                    TextSelector(TextSelectorConfig(multiline=True)),
                vol.Optional(CONF_PROXY_AUTH_MEMBERS, default=o.get(CONF_PROXY_AUTH_MEMBERS, "")):
                    TextSelector(TextSelectorConfig(multiline=True)),
                vol.Required(CONF_PROXY_AUTH_REMOTE, default=o.get(CONF_PROXY_AUTH_REMOTE, False)): bool,
                vol.Optional(CONF_OWNTRACKS_CUSTOM, default=o.get(CONF_OWNTRACKS_CUSTOM, "")):
                    TextSelector(TextSelectorConfig(multiline=True)),
                vol.Required(CONF_OWNTRACKS_CUSTOM_REMOTE, default=o.get(CONF_OWNTRACKS_CUSTOM_REMOTE, False)): bool,
                vol.Required(CONF_OWNTRACKS_CUSTOM_REVISION, default=o.get(CONF_OWNTRACKS_CUSTOM_REVISION, 1)):
                    vol.All(vol.Coerce(int), vol.Range(min=1, max=1000000)),
                **{
                    vol.Required(key, default=o.get(key, default)): (
                        vol.All(vol.Coerce(int), vol.Range(min=TRACKING_RANGES[key][0], max=TRACKING_RANGES[key][1]))
                        if key in TRACKING_RANGES else bool
                    )
                    for key, default in TRACKING_DEFAULTS.items()
                },
            }),
        )
