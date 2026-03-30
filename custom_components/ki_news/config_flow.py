"""Config flow for KI News integration."""

from __future__ import annotations

import logging

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
)

from .const import (
    CONF_API_KEY,
    CONF_FALLBACK,
    CONF_INTERVAL,
    CONF_MODEL,
    CONF_PROVIDER,
    DEFAULT_INTERVAL,
    DOMAIN,
    INTERVAL_OPTIONS,
    PROVIDERS,
)
from .providers import call_provider

_LOGGER = logging.getLogger(__name__)

_PROVIDER_SELECT = SelectSelector(
    SelectSelectorConfig(
        options=[
            SelectOptionDict(value=pid, label=p["name"])
            for pid, p in PROVIDERS.items()
        ]
    )
)

_INTERVAL_SELECT = SelectSelector(
    SelectSelectorConfig(
        options=[
            SelectOptionDict(value=str(k), label=v)
            for k, v in INTERVAL_OPTIONS.items()
        ]
    )
)


def _parse_interval(raw) -> int:
    """Ensure interval is always an int."""
    try:
        return int(raw)
    except (TypeError, ValueError):
        return DEFAULT_INTERVAL


class KiNewsConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for KI News."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        """Handle the initial setup step."""
        errors = {}

        if user_input is not None:
            provider = user_input[CONF_PROVIDER]
            api_key = user_input[CONF_API_KEY]
            model = user_input.get(CONF_MODEL, "")

            try:
                result = await call_provider(provider, api_key, model or None)
                _LOGGER.info(
                    "Provider-Test erfolgreich: %s (%s)",
                    result["provider_name"],
                    result["model"],
                )
            except Exception as exc:
                _LOGGER.error("Provider-Test fehlgeschlagen: %s", exc)
                errors["base"] = "cannot_connect"

            if not errors:
                await self.async_set_unique_id(DOMAIN)
                self._abort_if_unique_id_configured()

                return self.async_create_entry(
                    title=f"KI News ({PROVIDERS[provider]['name']})",
                    data={
                        CONF_PROVIDER: provider,
                        CONF_API_KEY: api_key,
                        CONF_MODEL: model,
                        CONF_INTERVAL: _parse_interval(
                            user_input.get(CONF_INTERVAL, DEFAULT_INTERVAL)
                        ),
                        CONF_FALLBACK: user_input.get(CONF_FALLBACK, True),
                    },
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_PROVIDER, default="gemini"): _PROVIDER_SELECT,
                vol.Required(CONF_API_KEY): str,
                vol.Optional(CONF_MODEL, default=""): str,
                vol.Required(
                    CONF_INTERVAL, default=str(DEFAULT_INTERVAL)
                ): _INTERVAL_SELECT,
                vol.Optional(CONF_FALLBACK, default=True): bool,
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Get the options flow handler."""
        return KiNewsOptionsFlow(config_entry)


class KiNewsOptionsFlow(config_entries.OptionsFlow):
    """Handle options for KI News."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        self._config_entry = config_entry

    async def async_step_init(self, user_input=None):
        """Manage the options."""
        errors = {}

        if user_input is not None:
            provider = user_input.get(CONF_PROVIDER, self._config_entry.data[CONF_PROVIDER])
            api_key = user_input.get(CONF_API_KEY, self._config_entry.data[CONF_API_KEY])
            model = user_input.get(CONF_MODEL, "")

            try:
                await call_provider(provider, api_key, model or None)
            except Exception:
                errors["base"] = "cannot_connect"

            if not errors:
                new_data = {
                    **self._config_entry.data,
                    **user_input,
                    CONF_INTERVAL: _parse_interval(
                        user_input.get(
                            CONF_INTERVAL,
                            self._config_entry.data.get(CONF_INTERVAL, DEFAULT_INTERVAL),
                        )
                    ),
                }
                self.hass.config_entries.async_update_entry(
                    self._config_entry, data=new_data
                )
                return self.async_create_entry(title="", data={})

        current = self._config_entry.data

        schema = vol.Schema(
            {
                vol.Required(
                    CONF_PROVIDER, default=current.get(CONF_PROVIDER, "gemini")
                ): _PROVIDER_SELECT,
                vol.Required(
                    CONF_API_KEY, default=current.get(CONF_API_KEY, "")
                ): str,
                vol.Optional(
                    CONF_MODEL, default=current.get(CONF_MODEL, "")
                ): str,
                vol.Required(
                    CONF_INTERVAL,
                    default=str(current.get(CONF_INTERVAL, DEFAULT_INTERVAL)),
                ): _INTERVAL_SELECT,
                vol.Optional(
                    CONF_FALLBACK, default=current.get(CONF_FALLBACK, True)
                ): bool,
            }
        )

        return self.async_show_form(
            step_id="init",
            data_schema=schema,
            errors=errors,
        )
