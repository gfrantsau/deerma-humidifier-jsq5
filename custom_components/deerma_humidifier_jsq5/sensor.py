from __future__ import annotations

from typing import ClassVar

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, EntityCategory, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DEVICE_FAULTS
from .entity import Jsq5Entity
from .utils import as_native_number, as_yes_no


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        [
            Jsq5RelativeHumidity(coordinator),
            Jsq5Temperature(coordinator),
            Jsq5DeviceFault(coordinator),
            Jsq5WaterShortage(coordinator),
            Jsq5WaterTankRemoved(coordinator),
        ]
    )


class Jsq5RelativeHumidity(Jsq5Entity, SensorEntity):
    """Report measured relative humidity."""

    _attr_name = "Relative Humidity"
    _attr_device_class = SensorDeviceClass.HUMIDITY
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_suggested_display_precision = 0
    _attr_state_class = "measurement"

    def __init__(self, coordinator) -> None:
        Jsq5Entity.__init__(self, coordinator, "relative_humidity")

    @property
    def native_value(self) -> int | float | None:
        return as_native_number(self.coordinator.value("relative_humidity"))


class Jsq5Temperature(Jsq5Entity, SensorEntity):
    """Report the built-in temperature reading without decimal display precision."""

    _attr_name = "Temperature"
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_suggested_display_precision = 0
    _attr_state_class = "measurement"

    def __init__(self, coordinator) -> None:
        Jsq5Entity.__init__(self, coordinator, "temperature")

    @property
    def native_value(self) -> int | float | None:
        return as_native_number(self.coordinator.value("temperature"))


class Jsq5DeviceFault(Jsq5Entity, SensorEntity):
    """Translate the device fault code into a readable diagnostic state."""

    _attr_name = "Device Fault"
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options: ClassVar[list[str]] = [*DEVICE_FAULTS.values(), "Unknown"]
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator) -> None:
        Jsq5Entity.__init__(self, coordinator, "fault")

    @property
    def native_value(self) -> str | None:
        value = self.coordinator.value("fault")
        if value is None:
            return None
        try:
            return DEVICE_FAULTS.get(int(value), "Unknown")
        except (TypeError, ValueError):
            return "Unknown"

    @property
    def extra_state_attributes(self) -> dict[str, int | None]:
        value = self.coordinator.value("fault")
        try:
            code = int(value) if value is not None else None
        except (TypeError, ValueError):
            code = None
        return {"fault_code": code}


class Jsq5WaterShortage(Jsq5Entity, SensorEntity):
    """Report water shortage as an explicit No/Yes diagnostic state."""

    _attr_name = "Water Shortage"
    _attr_icon = "mdi:water-alert"
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options: ClassVar[list[str]] = ["No", "Yes"]
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator) -> None:
        # Keep the existing unique ID suffix so the entity remains recognizable.
        Jsq5Entity.__init__(self, coordinator, "water_shortage_fault")

    @property
    def native_value(self) -> str | None:
        return as_yes_no(self.coordinator.value("water_shortage_fault"))


class Jsq5WaterTankRemoved(Jsq5Entity, SensorEntity):
    """Report tank removal as an explicit No/Yes diagnostic state."""

    _attr_name = "Water Tank Removed"
    _attr_icon = "mdi:water-alert"
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options: ClassVar[list[str]] = ["No", "Yes"]
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator) -> None:
        # Keep the previous unique ID suffix when moving from binary_sensor to sensor.
        Jsq5Entity.__init__(self, coordinator, "the_tank_filed")

    @property
    def native_value(self) -> str | None:
        return as_yes_no(self.coordinator.value("water_tank_removed"))
