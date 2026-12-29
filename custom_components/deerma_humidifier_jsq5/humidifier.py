from __future__ import annotations

from typing import ClassVar

from homeassistant.components.humidifier import (
    HumidifierDeviceClass,
    HumidifierEntity,
    HumidifierEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import MODE_OFF, MODES
from .entity import Jsq5Entity
from .utils import as_native_number


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities([Jsq5Humidifier(entry.runtime_data)])


class Jsq5Humidifier(Jsq5Entity, HumidifierEntity):
    """Expose JSQ5 power, fan level and target humidity natively."""

    _attr_name = "Humidifier"
    _attr_icon = "mdi:air-humidifier"
    _attr_device_class = HumidifierDeviceClass.HUMIDIFIER
    _attr_supported_features = HumidifierEntityFeature.MODES
    _attr_available_modes: ClassVar[list[str]] = [MODE_OFF, *MODES]
    _attr_min_humidity = 40
    _attr_max_humidity = 80

    def __init__(self, coordinator) -> None:
        Jsq5Entity.__init__(self, coordinator, "humidifier")

    @property
    def is_on(self) -> bool:
        value = self.coordinator.value("power")
        return bool(value) if value is not None else False

    @property
    def mode(self) -> str | None:
        if not self.is_on:
            return MODE_OFF

        value = self.coordinator.value("fan_level")
        for name, raw_value in MODES.items():
            if raw_value == value:
                return name
        return None

    @property
    def target_humidity(self) -> int | None:
        value = self.coordinator.value("target_humidity")
        try:
            return int(value) if value is not None else None
        except (TypeError, ValueError):
            return None

    @property
    def current_humidity(self) -> int | float | None:
        return as_native_number(self.coordinator.value("relative_humidity"))

    async def async_turn_on(self, **kwargs) -> None:
        await self.coordinator.async_set_property("power", True)

    async def async_turn_off(self, **kwargs) -> None:
        await self.coordinator.async_set_property("power", False)

    async def _async_ensure_powered(self) -> None:
        """Power on separately because JSQ5 rejects combined power writes."""
        if not self.is_on:
            await self.coordinator.async_set_property("power", True)

    async def async_set_mode(self, mode: str) -> None:
        if mode == MODE_OFF:
            await self.async_turn_off()
            return
        if mode not in MODES:
            raise ValueError(f"Unsupported JSQ5 mode: {mode}")

        await self._async_ensure_powered()
        await self.coordinator.async_set_property("fan_level", MODES[mode])

    async def async_set_humidity(self, humidity: int) -> None:
        try:
            target = round(float(humidity))
        except (TypeError, ValueError) as err:
            raise ValueError("Target humidity must be a number") from err

        target = max(self._attr_min_humidity, min(self._attr_max_humidity, target))
        await self._async_ensure_powered()
        await self.coordinator.async_set_property("target_humidity", target)
