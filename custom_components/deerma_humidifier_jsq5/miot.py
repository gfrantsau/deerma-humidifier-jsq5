from __future__ import annotations

import logging
from collections.abc import Iterable, Mapping
from typing import Any

from miio import Device
from miio.exceptions import DeviceError, DeviceException

from .spec import (
    MAX_PROPERTIES_PER_REQUEST,
    PROPERTY_SPECS,
    MiotPropertySpec,
)

_LOGGER = logging.getLogger(__name__)
SUCCESS_CODES = frozenset({0, 1})


class Jsq5MiotClient:
    """Low-level local MIoT client for deerma.humidifier.jsq5."""

    def __init__(self, host: str, token: str) -> None:
        self.host = host
        self.token = token
        self.device = Device(host, token, lazy_discover=False)

    @staticmethod
    def _result_items(response: Any) -> list[dict[str, Any]]:
        if isinstance(response, dict):
            value = response.get("result", response)
        else:
            value = response
        if isinstance(value, dict):
            return [value]
        if isinstance(value, list):
            return [item for item in value if isinstance(item, dict)]
        return []

    def _send(self, command: str, parameters: Any) -> Any:
        try:
            response = self.device.send(command, parameters)
        except TypeError as err:
            raise DeviceException(f"MiIO communication error: {err}") from err
        _LOGGER.debug("MiIO %s %s -> %s", command, parameters, response)
        return response

    def _read_once(self, specs: list[MiotPropertySpec]) -> dict[str, Any]:
        payload = [
            {"did": spec.did, "siid": spec.siid, "piid": spec.piid}
            for spec in specs
        ]
        response = self._send("get_properties", payload)
        items = self._result_items(response)
        if not items:
            raise DeviceException(f"MIoT read returned no result: {response}")

        by_iid = {(spec.siid, spec.piid): spec.key for spec in specs}
        by_did = {spec.did: spec.key for spec in specs}
        result: dict[str, Any] = {}
        for item in items:
            code = item.get("code")
            if code is not None and code not in SUCCESS_CODES:
                raise DeviceError(
                    {
                        "code": code,
                        "message": (
                            "MIoT property read rejected: "
                            f"SIID {item.get('siid')} / PIID {item.get('piid')}"
                        ),
                    }
                )
            if "value" not in item:
                continue
            key = by_iid.get((item.get("siid"), item.get("piid")))
            if key is None:
                key = by_did.get(str(item.get("did", "")))
            if key is not None:
                result[key] = item["value"]

        if not result:
            raise DeviceException(f"MIoT read returned no readable values: {response}")
        return result

    def _read_with_fallback(
        self, specs: list[MiotPropertySpec]
    ) -> dict[str, Any]:
        try:
            return self._read_once(specs)
        except DeviceError as err:
            if len(specs) == 1:
                _LOGGER.debug(
                    "Skipping unsupported JSQ5 property %s: %s",
                    specs[0].key,
                    err,
                )
                return {}

            _LOGGER.debug(
                "JSQ5 batch rejected for %s; splitting request: %s",
                [spec.key for spec in specs],
                err,
            )
            midpoint = len(specs) // 2
            merged: dict[str, Any] = {}
            merged.update(self._read_with_fallback(specs[:midpoint]))
            merged.update(self._read_with_fallback(specs[midpoint:]))
            return merged

    def read(self, names: Iterable[str]) -> dict[str, Any]:
        specs = [PROPERTY_SPECS[name] for name in names]
        if not specs:
            return {}

        merged: dict[str, Any] = {}
        for offset in range(0, len(specs), MAX_PROPERTIES_PER_REQUEST):
            chunk = specs[offset : offset + MAX_PROPERTIES_PER_REQUEST]
            merged.update(self._read_with_fallback(chunk))

        if not merged:
            raise DeviceException("No readable MIoT properties returned by JSQ5")
        return merged

    def set_property(self, name: str, value: Any) -> None:
        self.set_properties({name: value})

    def set_properties(self, values: Mapping[str, Any]) -> None:
        specs = []
        payload = []
        for name, value in values.items():
            spec = PROPERTY_SPECS[name]
            if not spec.writable:
                raise ValueError(f"JSQ5 property is read-only: {name}")
            specs.append(spec)
            payload.append(
                {
                    "did": spec.did,
                    "siid": spec.siid,
                    "piid": spec.piid,
                    "value": value,
                }
            )

        if not payload:
            return

        response = self._send("set_properties", payload)
        items = self._result_items(response)
        if not items:
            raise DeviceException(f"MIoT property write returned no result: {response}")

        for item in items:
            code = item.get("code")
            if code is not None and code not in SUCCESS_CODES:
                raise DeviceException(f"MIoT property write rejected: {response}")

        if len(items) < len(specs):
            raise DeviceException(f"MIoT property write returned incomplete result: {response}")
