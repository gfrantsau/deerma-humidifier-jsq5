from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
    UpdateFailedUnreachable,
)
from miio.exceptions import DeviceException

from .const import (
    CONF_POLL_INTERVAL,
    CONF_TOKEN,
    DEFAULT_POLL_INTERVAL,
    DOMAIN,
    MAX_POLL_INTERVAL,
    MIN_POLL_INTERVAL,
    MODEL,
)
from .miot import Jsq5MiotClient
from .spec import POLL_PROPERTIES, PROPERTY_SPECS

_LOGGER = logging.getLogger(__name__)


class Jsq5Coordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinate locally-polled MIoT state for one JSQ5 humidifier."""

    def __init__(self, hass, entry: ConfigEntry) -> None:
        self.hass = hass
        self.host = entry.data[CONF_HOST]
        self.token = entry.data[CONF_TOKEN]
        self.unique_id = entry.unique_id or self.host
        raw_interval = entry.options.get(
            CONF_POLL_INTERVAL,
            entry.data.get(CONF_POLL_INTERVAL, DEFAULT_POLL_INTERVAL),
        )
        try:
            self.poll_interval = max(
                MIN_POLL_INTERVAL,
                min(MAX_POLL_INTERVAL, round(float(raw_interval))),
            )
        except (TypeError, ValueError):
            self.poll_interval = DEFAULT_POLL_INTERVAL

        self.client = Jsq5MiotClient(self.host, self.token)
        super().__init__(
            hass,
            _LOGGER,
            name="Deerma JSQ5 Humidifier",
            update_interval=timedelta(seconds=self.poll_interval),
            config_entry=entry,
            always_update=False,
        )

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            values = await self.hass.async_add_executor_job(
                self.client.read, POLL_PROPERTIES
            )
            if not values and not self.data:
                raise DeviceException("No MIoT properties returned")

            data = dict(self.data or {})
            data.update(values)
            return data
        except (DeviceException, OSError, TimeoutError) as err:
            raise UpdateFailedUnreachable(
                f"Unable to reach {MODEL} at {self.host}: {err}"
            ) from err
        except Exception as err:
            raise UpdateFailed(
                f"Error communicating with {MODEL}: {err}"
            ) from err

    def value(self, key: str) -> Any:
        return self.data_or_none.get(key) if self.data_or_none else None

    async def async_set_properties(self, values: dict[str, Any]) -> None:
        if not values:
            return

        for key in values:
            if key not in PROPERTY_SPECS or not PROPERTY_SPECS[key].writable:
                raise ValueError(f"Unknown or read-only JSQ5 property: {key}")

        await self.hass.async_add_executor_job(
            self.client.set_properties,
            values,
        )
        data = dict(self.data or {})
        data.update(values)
        self.async_set_updated_data(data)
        await self.async_request_refresh()

    async def async_set_property(self, key: str, value: Any) -> None:
        await self.async_set_properties({key: value})

    @property
    def device_info(self) -> dict[str, Any]:
        return {
            "identifiers": {(DOMAIN, self.unique_id)},
            "name": "Mi Smart Antibacterial Humidifier",
            "manufacturer": "Xiaomi / Deerma",
            "model": MODEL,
            "configuration_url": f"http://{self.host}",
        }
