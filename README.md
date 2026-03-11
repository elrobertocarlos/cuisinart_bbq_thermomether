# Cuisinart Easy Connect BBQ Thermometer

Home Assistant custom integration for the Cuisinart Easy Connect BBQ Thermometer
(model CGWM-043, FCCID 2ATK8-CGWM-043). This integration uses local BLE and
notifications to read probe temperatures.

## Features

- Bluetooth discovery with user confirmation
- Probe 1 and Probe 2 temperature sensors
- Firmware and System ID sensors
- Raw FFE4 sensor for troubleshooting

## Installation

1. Copy this repository into your Home Assistant `custom_components` folder.
2. Restart Home Assistant.

## Configuration

1. Go to Settings -> Devices & Services -> Add Integration.
2. Search for "Cuisinart Easy Connect BBQ Thermometer".
3. Confirm the discovered device or select it from the list.

## Notes

- The official app appears to be retired, so this integration uses BLE directly.
- Probe temperatures are parsed from the FFE4 characteristic.
- If you can provide additional BLE logs, it will help validate edge cases.
