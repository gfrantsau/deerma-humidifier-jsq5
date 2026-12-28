from __future__ import annotations

from typing import ClassVar

from homeassistant.components.light import ColorMode, LightEntity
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
    async_add_entities([Jsq5IndicatorLight(entry.runtime_data)])


class Jsq5IndicatorLight(Jsq5Entity, LightEntity):
    """Control the device's binary indicator light."""

    _attr_name = "Indicator Light"
    _attr_icon = "mdi:lightbulb"
    _attr_supported_color_modes: ClassVar[set[ColorMode]] = {ColorMode.ONOFF}
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator) -> None:
        Jsq5Entity.__init__(self, coordinator, "indicator_light")

    @property
    def is_on(self) -> bool:
        value = self.coordinator.value("indicator_light")
        return bool(value) if value is not None else False

    @property
    def color_mode(self) -> ColorMode:
        return ColorMode.ONOFF

    async def async_turn_on(self, **kwargs) -> None:
        await self.coordinator.async_set_property("indicator_light", True)

    async def async_turn_off(self, **kwargs) -> None:
        await self.coordinator.async_set_property("indicator_light", False)
