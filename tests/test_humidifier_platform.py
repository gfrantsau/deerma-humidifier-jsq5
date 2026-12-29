from __future__ import annotations

import importlib
import importlib.util
import sys
import types
from enum import IntFlag, StrEnum
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PLATFORM_PACKAGE = "deerma_humidifier_jsq5_platform_testpkg"
PLATFORM_DIR = ROOT / "custom_components" / "deerma_humidifier_jsq5"


def _load_platform(monkeypatch):
    def package(name: str) -> types.ModuleType:
        module = types.ModuleType(name)
        module.__path__ = []
        monkeypatch.setitem(sys.modules, name, module)
        return module

    homeassistant = package("homeassistant")
    components = package("homeassistant.components")
    helpers = package("homeassistant.helpers")
    humidifier_component = types.ModuleType(
        "homeassistant.components.humidifier"
    )
    config_entries = types.ModuleType("homeassistant.config_entries")
    core = types.ModuleType("homeassistant.core")
    entity_platform = types.ModuleType("homeassistant.helpers.entity_platform")

    class CurrentHumidifierFeature(IntFlag):
        MODES = 1

    class CurrentHumidifierDeviceClass(StrEnum):
        HUMIDIFIER = "humidifier"

    class HumidifierEntity:
        pass

    humidifier_component.HumidifierDeviceClass = CurrentHumidifierDeviceClass
    humidifier_component.HumidifierEntity = HumidifierEntity
    humidifier_component.HumidifierEntityFeature = CurrentHumidifierFeature
    config_entries.ConfigEntry = type("ConfigEntry", (), {})
    core.HomeAssistant = type("HomeAssistant", (), {})
    entity_platform.AddEntitiesCallback = object

    for name, module in (
        ("homeassistant.components.humidifier", humidifier_component),
        ("homeassistant.config_entries", config_entries),
        ("homeassistant.core", core),
        ("homeassistant.helpers.entity_platform", entity_platform),
    ):
        monkeypatch.setitem(sys.modules, name, module)

    homeassistant.components = components
    homeassistant.helpers = helpers
    components.humidifier = humidifier_component
    helpers.entity_platform = entity_platform

    platform_package = types.ModuleType(PLATFORM_PACKAGE)
    platform_package.__path__ = [str(PLATFORM_DIR)]
    monkeypatch.setitem(sys.modules, PLATFORM_PACKAGE, platform_package)

    entity_module = types.ModuleType(f"{PLATFORM_PACKAGE}.entity")

    class Jsq5Entity:
        def __init__(self, coordinator, key: str) -> None:
            self.coordinator = coordinator

    entity_module.Jsq5Entity = Jsq5Entity
    monkeypatch.setitem(sys.modules, entity_module.__name__, entity_module)

    importlib.import_module(f"{PLATFORM_PACKAGE}.const")
    importlib.import_module(f"{PLATFORM_PACKAGE}.utils")
    path = PLATFORM_DIR / "humidifier.py"
    spec = importlib.util.spec_from_file_location(
        f"{PLATFORM_PACKAGE}.humidifier", path
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, module)
    spec.loader.exec_module(module)
    return module


def test_humidifier_platform_imports_with_current_ha_features(monkeypatch) -> None:
    """The current HA API exposes MODES but no TARGET_HUMIDITY feature flag."""
    module = _load_platform(monkeypatch)

    humidifier_component = sys.modules["homeassistant.components.humidifier"]
    current_features = humidifier_component.HumidifierEntityFeature

    assert not hasattr(current_features, "TARGET_HUMIDITY")
    assert module.Jsq5Humidifier._attr_supported_features == current_features.MODES
    assert hasattr(module.Jsq5Humidifier, "async_set_humidity")


class FakeCoordinator:
    def __init__(self, power: bool) -> None:
        self.states = {
            "power": power,
            "fan_level": 1,
            "target_humidity": 40,
        }
        self.calls: list[tuple[str, object, object | None]] = []

    def value(self, key: str):
        return self.states.get(key)

    async def async_set_property(self, key: str, value):
        self.calls.append(("property", key, value))
        self.states[key] = value

    async def async_set_properties(self, values):
        self.calls.append(("properties", values, None))
        self.states.update(values)


@pytest.mark.asyncio
async def test_set_mode_powers_on_with_separate_writes(monkeypatch) -> None:
    """JSQ5 rejects power and fan-level in the same set_properties request."""
    module = _load_platform(monkeypatch)
    coordinator = FakeCoordinator(power=False)
    entity = module.Jsq5Humidifier(coordinator)

    await entity.async_set_mode("Low")

    assert coordinator.calls == [
        ("property", "power", True),
        ("property", "fan_level", module.MODES["Low"]),
    ]
    assert coordinator.value("power") is True
    assert coordinator.value("fan_level") == module.MODES["Low"]


@pytest.mark.asyncio
async def test_set_humidity_powers_on_with_separate_writes(monkeypatch) -> None:
    module = _load_platform(monkeypatch)
    coordinator = FakeCoordinator(power=False)
    entity = module.Jsq5Humidifier(coordinator)

    await entity.async_set_humidity(55)

    assert coordinator.calls == [
        ("property", "power", True),
        ("property", "target_humidity", 55),
    ]
    assert coordinator.value("power") is True
    assert coordinator.value("target_humidity") == 55


@pytest.mark.asyncio
async def test_set_mode_does_not_write_power_when_already_on(monkeypatch) -> None:
    module = _load_platform(monkeypatch)
    coordinator = FakeCoordinator(power=True)
    entity = module.Jsq5Humidifier(coordinator)

    await entity.async_set_mode("High")

    assert coordinator.calls == [
        ("property", "fan_level", module.MODES["High"]),
    ]
