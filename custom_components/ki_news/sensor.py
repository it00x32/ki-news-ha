"""Sensor platform for KI News."""

from __future__ import annotations

from datetime import datetime

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, VERSION


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up KI News sensor from a config entry."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([KiNewsSensor(coordinator, entry)])


class KiNewsSensor(CoordinatorEntity, SensorEntity):
    """Sensor that exposes the latest KI News."""

    _attr_has_entity_name = True
    _attr_icon = "mdi:newspaper-variant-outline"

    def __init__(self, coordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._entry = entry
        self._attr_unique_id = f"{DOMAIN}_{entry.entry_id}"
        self._attr_name = "KI News"

    @property
    def native_value(self) -> str | None:
        """Return the timestamp of the last successful fetch as state."""
        if self.coordinator.data:
            return datetime.now().strftime("%d.%m.%Y, %H:%M")
        return None

    @property
    def extra_state_attributes(self) -> dict:
        """Return news text, provider, model, status as attributes."""
        data = self.coordinator.data or {}
        return {
            "news": data.get("news", ""),
            "provider": data.get("provider_name", data.get("provider", "")),
            "model": data.get("model", ""),
            "status": data.get("status", "unknown"),
            "error": data.get("error"),
            "integration_version": VERSION,
        }

    @property
    def available(self) -> bool:
        """Return True if coordinator has data."""
        return self.coordinator.last_update_success
