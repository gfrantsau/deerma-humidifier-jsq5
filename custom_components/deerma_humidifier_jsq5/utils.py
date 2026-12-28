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
