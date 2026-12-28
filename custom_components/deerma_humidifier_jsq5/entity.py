from __future__ import annotations

from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .coordinator import Jsq5Coordinator


class Jsq5Entity(CoordinatorEntity[Jsq5Coordinator]):
    """Base entity shared by all JSQ5 platforms."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: Jsq5Coordinator, key: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.unique_id}_{key}"

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if self.coordinator.last_update_success:
            self.async_write_ha_state()

    @property
    def device_info(self) -> dict:
        return self.coordinator.device_info
