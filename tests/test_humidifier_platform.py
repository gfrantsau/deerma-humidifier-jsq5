from __future__ import annotations

import importlib
import importlib.util
import sys
import types
from enum import IntFlag, StrEnum
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLATFORM_PACKAGE = "deerma_humidifier_jsq5_platform_testpkg"
PLATFORM_DIR = ROOT / "custom_components" / "deerma_humidifier_jsq5"


def test_humidifier_platform_imports_with_current_ha_features(monkeypatch) -> None:
    """The current HA API exposes MODES but no TARGET_HUMIDITY feature flag."""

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
    path = PLATFORM_DIR / "humidifier.py"
    spec = importlib.util.spec_from_file_location(
        f"{PLATFORM_PACKAGE}.humidifier", path
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, module)
    spec.loader.exec_module(module)

    assert not hasattr(CurrentHumidifierFeature, "TARGET_HUMIDITY")
    assert (
        module.Jsq5Humidifier._attr_supported_features
        == CurrentHumidifierFeature.MODES
    )
    assert hasattr(module.Jsq5Humidifier, "async_set_humidity")
