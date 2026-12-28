from __future__ import annotations

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import Jsq5Entity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities([Jsq5Alarm(entry.runtime_data)])


class Jsq5Alarm(Jsq5Entity, SwitchEntity):
    """Control notification sounds (the MIoT alarm property)."""

    _attr_name = "Alarm"
    _attr_icon = "mdi:volume-high"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator) -> None:
        Jsq5Entity.__init__(self, coordinator, "alarm")

    @property
    def is_on(self) -> bool:
        value = self.coordinator.value("alarm")
        return bool(value) if value is not None else False

    async def async_turn_on(self, **kwargs) -> None:
        await self.coordinator.async_set_property("alarm", True)

    async def async_turn_off(self, **kwargs) -> None:
        await self.coordinator.async_set_property("alarm", False)
