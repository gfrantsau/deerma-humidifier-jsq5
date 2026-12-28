from __future__ import annotations

from math import isfinite


def as_native_number(value: object) -> int | float | None:
    """Return integral readings as int without truncating fractional readings."""
    if value is None or isinstance(value, bool):
        return None

    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None

    if not isfinite(number):
        return None

    return int(number) if number.is_integer() else number


def as_yes_no(value: object) -> str | None:
    """Convert a MIoT boolean value to an explicit No/Yes state."""
    if value is True or value == 1:
        return "Yes"
    if value is False or value == 0:
        return "No"
    return None
