from __future__ import annotations

from dataclasses import dataclass
from typing import Final


@dataclass(frozen=True, slots=True)
class MiotPropertySpec:
    key: str
    siid: int
    piid: int
    writable: bool = True

    @property
    def did(self) -> str:
        return f"{self.siid}-{self.piid}"


@dataclass(frozen=True, slots=True)
class MiotActionSpec:
    key: str
    siid: int
    aiid: int


PROPERTY_SPECS: Final = {
    "power": MiotPropertySpec("power", 2, 1),
    "fault": MiotPropertySpec("fault", 2, 2, writable=False),
    "fan_level": MiotPropertySpec("fan_level", 2, 5),
    "target_humidity": MiotPropertySpec("target_humidity", 2, 6),
    "relative_humidity": MiotPropertySpec(
        "relative_humidity", 3, 1, writable=False
    ),
    "temperature": MiotPropertySpec("temperature", 3, 7, writable=False),
    "alarm": MiotPropertySpec("alarm", 5, 1),
    "indicator_light": MiotPropertySpec("indicator_light", 6, 1),
    "water_shortage_fault": MiotPropertySpec(
        "water_shortage_fault", 7, 1, writable=False
    ),
    "the_tank_filed": MiotPropertySpec(
        "the_tank_filed", 7, 2, writable=False
    ),
}

# The upstream model customization caps each get_properties request at four.
MAX_PROPERTIES_PER_REQUEST: Final = 4

POLL_PROPERTIES: Final = (
    "power",
    "fault",
    "fan_level",
    "target_humidity",
    "relative_humidity",
    "temperature",
    "alarm",
    "indicator_light",
    "water_shortage_fault",
    "the_tank_filed",
)

# JSQ5 has no actions in its published MIoT device profile.
ACTION_SPECS: Final = {}
