from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.typing import ConfigType

from .const import DOMAIN
from .coordinator import Jsq5Coordinator

PLATFORMS = [
    Platform.HUMIDIFIER,
    Platform.LIGHT,
    Platform.SWITCH,
    Platform.SENSOR,
]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


def _remove_legacy_binary_sensors(
    hass: HomeAssistant, coordinator: Jsq5Coordinator
) -> None:
    """Remove old binary_sensor registry entries replaced by No/Yes sensors."""
    registry = er.async_get(hass)
    legacy_unique_ids = (
        f"{coordinator.unique_id}_water_shortage_fault",
        f"{coordinator.unique_id}_the_tank_filed",
    )
    for unique_id in legacy_unique_ids:
        entity_id = registry.async_get_entity_id(
            Platform.BINARY_SENSOR, DOMAIN, unique_id
        )
        if entity_id is not None:
            registry.async_remove(entity_id)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    coordinator = Jsq5Coordinator(hass, entry)
    entry.runtime_data = coordinator
    await coordinator.async_config_entry_first_refresh()
    _remove_legacy_binary_sensors(hass, coordinator)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
