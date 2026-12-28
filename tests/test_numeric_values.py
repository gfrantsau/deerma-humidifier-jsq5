from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UTILS_PATH = (
    ROOT
    / "custom_components"
    / "deerma_humidifier_jsq5"
    / "utils.py"
)

spec = importlib.util.spec_from_file_location("jsq5_utils_under_test", UTILS_PATH)
assert spec is not None and spec.loader is not None
utils = importlib.util.module_from_spec(spec)
spec.loader.exec_module(utils)


def test_integral_sensor_values_are_returned_as_int() -> None:
    assert utils.as_native_number(45) == 45
    assert type(utils.as_native_number(45)) is int
    assert utils.as_native_number(45.0) == 45
    assert type(utils.as_native_number(45.0)) is int
    assert utils.as_native_number("22.0") == 22
    assert type(utils.as_native_number("22.0")) is int


def test_fractional_values_are_not_truncated() -> None:
    assert utils.as_native_number(22.5) == 22.5
    assert type(utils.as_native_number(22.5)) is float


def test_invalid_or_non_finite_values_return_none() -> None:
    assert utils.as_native_number(None) is None
    assert utils.as_native_number("not-a-number") is None
    assert utils.as_native_number(True) is None
    assert utils.as_native_number(float("nan")) is None
    assert utils.as_native_number(float("inf")) is None


def test_boolean_diagnostics_return_explicit_no_and_yes() -> None:
    assert utils.as_yes_no(False) == "No"
    assert utils.as_yes_no(0) == "No"
    assert utils.as_yes_no(True) == "Yes"
    assert utils.as_yes_no(1) == "Yes"
    assert utils.as_yes_no(None) is None
    assert utils.as_yes_no("unknown") is None
