"""KI News – LLM-basierte Nachrichtenübersicht für Home Assistant."""

from __future__ import annotations

import logging
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    CONF_API_KEY,
    CONF_FALLBACK,
    CONF_INTERVAL,
    CONF_MODEL,
    CONF_PROVIDER,
    DEFAULT_INTERVAL,
    DOMAIN,
    VERSION,
)
from .providers import call_with_fallback

_LOGGER = logging.getLogger(__name__)

PLATFORMS = ["sensor"]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up KI News from a config entry."""
    coordinator = KiNewsCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    entry.async_on_unload(entry.add_update_listener(_async_update_listener))

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unload_ok


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Handle options update — restart coordinator with new interval/provider."""
    await hass.config_entries.async_reload(entry.entry_id)


class KiNewsCoordinator(DataUpdateCoordinator):
    """Coordinator that periodically fetches news from LLM providers."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        try:
            interval = int(entry.data.get(CONF_INTERVAL, DEFAULT_INTERVAL))
        except (TypeError, ValueError):
            interval = DEFAULT_INTERVAL
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=interval),
        )
        self.entry = entry
        self.version = VERSION

    async def _async_update_data(self) -> dict:
        """Fetch news from LLM provider."""
        data = self.entry.data
        provider_id = data[CONF_PROVIDER]
        api_key = data[CONF_API_KEY]
        model = data.get(CONF_MODEL) or None
        fallback = data.get(CONF_FALLBACK, True)

        fallback_keys = None
        if fallback:
            fallback_keys = {}

        try:
            result = await call_with_fallback(
                provider_id, api_key, model, fallback_keys
            )
            return {
                "news": result["text"],
                "provider": result["provider"],
                "provider_name": result["provider_name"],
                "model": result["model"],
                "status": "ok",
                "error": None,
            }
        except Exception as exc:
            _LOGGER.error("News-Abruf fehlgeschlagen: %s", exc)
            raise UpdateFailed(f"News-Abruf fehlgeschlagen: {exc}") from exc
