from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "deerma_humidifier_jsq5_testpkg"
PKG_PATH = ROOT / "custom_components" / "deerma_humidifier_jsq5"

pkg = types.ModuleType(PACKAGE)
pkg.__path__ = [str(PKG_PATH)]
sys.modules.setdefault(PACKAGE, pkg)

fake_miio = types.ModuleType("miio")


class FakeDevice:
    def __init__(self, *args, **kwargs):
        self.calls = []

    def send(self, command, parameters):
        self.calls.append((command, parameters))
        return {"result": [{"code": 0}]}


fake_miio.Device = FakeDevice
fake_exceptions = types.ModuleType("miio.exceptions")


class FakeDeviceException(Exception):
    pass


class FakeDeviceError(Exception):
    pass


fake_exceptions.DeviceException = FakeDeviceException
fake_exceptions.DeviceError = FakeDeviceError
sys.modules.setdefault("miio", fake_miio)
sys.modules.setdefault("miio.exceptions", fake_exceptions)


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(f"{PACKAGE}.{name}", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


spec_module = _load_module("spec", PKG_PATH / "spec.py")
miot_module = _load_module("miot", PKG_PATH / "miot.py")


def _client(device):
    client = miot_module.Jsq5MiotClient.__new__(
        miot_module.Jsq5MiotClient
    )
    client.device = device
    return client


def test_jsq5_mapping_contains_only_the_supported_properties() -> None:
    properties = spec_module.PROPERTY_SPECS

    assert len(properties) == 10
    assert (properties["power"].siid, properties["power"].piid) == (2, 1)
    assert (properties["fault"].siid, properties["fault"].piid) == (2, 2)
    assert (properties["fan_level"].siid, properties["fan_level"].piid) == (
        2,
        5,
    )
    assert (
        properties["target_humidity"].siid,
        properties["target_humidity"].piid,
    ) == (2, 6)
    assert (
        properties["water_shortage_fault"].siid,
        properties["water_shortage_fault"].piid,
    ) == (7, 1)
    assert (
        properties["water_tank_removed"].siid,
        properties["water_tank_removed"].piid,
    ) == (7, 2)
    assert "the_tank_filed" not in properties
    assert "overwet_protect" not in properties
    assert not hasattr(spec_module, "ACTION_SPECS")


def test_jsq5_polling_respects_four_property_limit() -> None:
    assert spec_module.MAX_PROPERTIES_PER_REQUEST == 4
    assert len(spec_module.POLL_PROPERTIES) == 10


def test_reads_are_split_into_three_bounded_batches() -> None:
    class RecordingDevice:
        def __init__(self):
            self.calls = []

        def send(self, command, parameters):
            self.calls.append((command, parameters))
            return {
                "result": [
                    {
                        "siid": item["siid"],
                        "piid": item["piid"],
                        "code": 0,
                        "value": True,
                    }
                    for item in parameters
                ]
            }

    device = RecordingDevice()
    client = _client(device)
    values = client.read(spec_module.POLL_PROPERTIES)

    assert len(values) == 10
    assert [len(call[1]) for call in device.calls] == [4, 4, 2]
    assert all(call[0] == "get_properties" for call in device.calls)


def test_device_rejection_falls_back_to_individual_reads() -> None:
    class BatchLimitedDevice:
        def send(self, command, parameters):
            if len(parameters) > 1:
                raise FakeDeviceError(
                    {"code": -1, "message": "batch rejected"}
                )
            item = parameters[0]
            return {
                "result": [
                    {
                        "siid": item["siid"],
                        "piid": item["piid"],
                        "code": 0,
                        "value": item["piid"],
                    }
                ]
            }

    client = _client(BatchLimitedDevice())
    values = client.read(("power", "fault"))

    assert values == {"power": 1, "fault": 2}


def test_transport_failure_does_not_trigger_property_fallback() -> None:
    class OfflineDevice:
        def __init__(self):
            self.calls = 0

        def send(self, command, parameters):
            self.calls += 1
            raise FakeDeviceException("device is offline")

    device = OfflineDevice()
    client = _client(device)

    try:
        client.read(("power", "fault"))
    except FakeDeviceException:
        pass
    else:
        raise AssertionError("Expected the transport failure to propagate")

    assert device.calls == 1


def test_property_write_uses_exact_miot_identifiers() -> None:
    class RecordingDevice:
        def __init__(self):
            self.calls = []

        def send(self, command, parameters):
            self.calls.append((command, parameters))
            return {"result": [{"code": 0}, {"code": 0}]}

    device = RecordingDevice()
    client = _client(device)
    client.set_properties({"power": True, "fan_level": 4})

    assert device.calls == [
        (
            "set_properties",
            [
                {
                    "did": "2-1",
                    "siid": 2,
                    "piid": 1,
                    "value": True,
                },
                {
                    "did": "2-5",
                    "siid": 2,
                    "piid": 5,
                    "value": 4,
                },
            ],
        )
    ]


def test_read_only_properties_cannot_be_written() -> None:
    client = _client(FakeDevice())

    try:
        client.set_property("fault", 0)
    except ValueError as err:
        assert "read-only" in str(err)
    else:
        raise AssertionError("Expected a read-only property write to fail")


def test_result_items_normalizes_dictionary_and_list_responses() -> None:
    assert miot_module.Jsq5MiotClient._result_items(
        {"result": [{"code": 0, "value": True}]}
    ) == [{"code": 0, "value": True}]
    assert miot_module.Jsq5MiotClient._result_items(
        {"code": 0, "value": 5}
    ) == [{"code": 0, "value": 5}]
