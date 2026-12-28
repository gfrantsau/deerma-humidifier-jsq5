# Deerma Humidifier JSQ5 Local

A fully local Home Assistant custom integration for the **Mi Smart Antibacterial Humidifier** (**deerma.humidifier.jsq5**). It connects directly to the humidifier over the local network using its IP address and Xiaomi 32-character MIoT token. Xiaomi Cloud is not used.

## Supported device

- Model: **deerma.humidifier.jsq5**
- Product: Mi Smart Antibacterial Humidifier
- Protocol: local MIoT over MiIO

## Home Assistant entities

| Entity | Function |
| --- | --- |
| Humidifier | Power, operating mode and target humidity |
| Indicator Light | Turn the device indicator on or off |
| Alarm | Enable or disable notification sounds |
| Relative Humidity | Current room humidity (%) |
| Temperature | Current temperature (°C) |
| Device Fault | Diagnostic fault state |
| Water Shortage | Diagnostic enum sensor: `No` / `Yes` (`Yes` means a shortage fault is active) |
| Water Tank Removed | Diagnostic enum sensor: `No` / `Yes` (`Yes` means the tank is removed) |

The Humidifier entity exposes the four device modes as **Low**, **Medium**, **High** and **Constant Humidity**, plus **Off**. Target humidity is adjustable from 40% to 80% in 1% steps. Changing the mode or target humidity while the device is off turns it on, matching the behavior of the original xiaomi_miot integration.

## Device mapping

| Function | MIoT property | Access |
| --- | --- | --- |
| Power | SIID 2 / PIID 1 | Read / write |
| Device fault | SIID 2 / PIID 2 | Read |
| Fan level / mode | SIID 2 / PIID 5 | Read / write |
| Target humidity | SIID 2 / PIID 6 | Read / write |
| Relative humidity | SIID 3 / PIID 1 | Read |
| Temperature | SIID 3 / PIID 7 | Read |
| Notification sound | SIID 5 / PIID 1 | Read / write |
| Indicator light | SIID 6 / PIID 1 | Read / write |
| Water shortage fault | SIID 7 / PIID 1 | Read |
| Water tank removed | SIID 7 / PIID 2 | Read |

JSQ5 is configured in xiaomi_miot with a maximum of **four properties per MIoT request**. This integration preserves that model-specific constraint and reads the ten supported properties in three batches. The status polling interval is configurable from 5 to 120 seconds (default: 10 seconds).

The device fault sensor reports **No Faults**, **Insufficient Water** or **Water Separation**. The two read-only custom properties are exposed as diagnostic enum sensors with explicit **No** / **Yes** states. **Water Shortage** is Yes when the device reports a water-shortage fault. **Water Tank Removed** is Yes when the tank is removed. During upgrade, the integration removes the superseded binary-sensor registry entries; these two entities now belong to the `sensor` domain.

The JSQ5 MIoT profile reports relative humidity as **uint8** (0–100%, step 1) and temperature as **int8** (−30 to 100 °C, step 1). Both readings are transmitted as whole numbers. The integration keeps integral readings as integers and explicitly sets display precision to zero for both sensors.

The MIoT profile also defines two custom events (lack of water and bringing the tank) and several properties used by other humidifier models. Those are not represented as ordinary JSQ5 states and are not exposed as fake or unsupported controls. Event subscription is not part of this local polling integration.

## Installation

Copy the **custom_components/deerma_humidifier_jsq5** directory into the Home Assistant **config/custom_components** directory, restart Home Assistant, then add **Deerma Humidifier JSQ5 Local** from Settings → Devices & services.

Enter the humidifier's local IP address, its 32-character hexadecimal MIoT token and the polling interval. The polling interval can later be changed from the integration's options (gear icon).

## Development

The repository includes protocol/specification tests for MIoT batching, writes, read-only properties and transport failures, translation checks and a GitHub Actions CI workflow.
