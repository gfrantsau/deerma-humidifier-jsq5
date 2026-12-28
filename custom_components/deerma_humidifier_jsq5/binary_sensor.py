from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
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
    coordinator = entry.runtime_data
    async_add_entities(
        [
            Jsq5WaterShortageFault(coordinator),
            Jsq5WaterTankRemoved(coordinator),
        ]
    )


class Jsq5WaterShortageFault(Jsq5Entity, BinarySensorEntity):
    """Report the device's water-shortage fault flag."""

    _attr_name = "Water Shortage Fault"
    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator) -> None:
        Jsq5Entity.__init__(self, coordinator, "water_shortage_fault")

    @property
    def is_on(self) -> bool | None:
        value = self.coordinator.value("water_shortage_fault")
        return bool(value) if value is not None else None


class Jsq5WaterTankRemoved(Jsq5Entity, BinarySensorEntity):
    """Report whether the removable water tank is removed from the device."""

    _attr_name = "Water Tank Removed"
    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_icon = "mdi:water-alert"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator) -> None:
        # Keep the existing unique ID so entity registry entries and automations survive.
        Jsq5Entity.__init__(self, coordinator, "the_tank_filed")

    @property
    def is_on(self) -> bool | None:
        value = self.coordinator.value("water_tank_removed")
        return bool(value) if value is not None else None
