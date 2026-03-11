"""Sensor platform for Cuisinart Easy Connect."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import EntityCategory, UnitOfTemperature

from .const import ASCII_CHARACTERISTICS, LOGGER
from .entity import CuisinartEasyConnectEntity

FFE4_FOOTER = 0xA5
FFE4_MIN_LENGTH_WITH_CHECKSUM = 12
FFE4_MIN_DATA_LENGTH = 8
MAX_BCD_DIGIT = 9

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddEntitiesCallback

    from .coordinator import CuisinartEasyConnectDataUpdateCoordinator
    from .data import CuisinartEasyConnectConfigEntry

ENTITY_DESCRIPTIONS = (
    SensorEntityDescription(
        key="2a26",
        name="Firmware",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorEntityDescription(
        key="2a23",
        name="System ID",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorEntityDescription(
        key="probe1_temp",
        name="Probe 1 Temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="probe2_temp",
        name="Probe 2 Temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="ffe4",
        name="Temperature Raw",
        icon="mdi:thermometer",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
)


def _bcd_temp(byte1: int, byte2: int) -> float | None:
    if (byte1, byte2) in {(0xC0, 0x00), (0x00, 0xC0)}:
        return None

    if byte1 & 0x80:
        tens = byte1 & 0x0F
        ones = byte2 >> 4
        if tens > MAX_BCD_DIGIT or ones > MAX_BCD_DIGIT:
            return None
        magnitude = tens * 10 + ones
        return float(-magnitude)

    digits = [byte1 >> 4, byte1 & 0x0F, byte2 >> 4, byte2 & 0x0F]
    if any(digit > MAX_BCD_DIGIT for digit in digits):
        return None

    value = digits[0] * 1000 + digits[1] * 100 + digits[2] * 10 + digits[3]
    return value / 10.0


def _parse_ffe4(raw: str) -> tuple[float | None, float | None]:
    try:
        data = bytes.fromhex(raw)
    except ValueError:
        return (None, None)

    if len(data) < FFE4_MIN_DATA_LENGTH:
        return (None, None)

    if len(data) >= FFE4_MIN_LENGTH_WITH_CHECKSUM:
        checksum = 0
        for byte in data[:10]:
            checksum ^= byte
        if data[10] != checksum:
            LOGGER.debug("FFE4 checksum mismatch: %s", raw)
        if data[11] != FFE4_FOOTER:
            LOGGER.debug("FFE4 footer mismatch: %s", raw)

    probe1 = _bcd_temp(data[4], data[5])
    probe2 = _bcd_temp(data[6], data[7])
    return (probe1, probe2)


async def async_setup_entry(
    hass: HomeAssistant,  # noqa: ARG001 Unused function argument: `hass`
    entry: CuisinartEasyConnectConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the sensor platform."""
    async_add_entities(
        CuisinartEasyConnectSensor(
            coordinator=entry.runtime_data.coordinator,
            entity_description=entity_description,
        )
        for entity_description in ENTITY_DESCRIPTIONS
    )


class CuisinartEasyConnectSensor(CuisinartEasyConnectEntity, SensorEntity):
    """Cuisinart Easy Connect sensor class."""

    def __init__(
        self,
        coordinator: CuisinartEasyConnectDataUpdateCoordinator,
        entity_description: SensorEntityDescription,
    ) -> None:
        """Initialize the sensor class."""
        self.entity_description = entity_description
        super().__init__(coordinator, entity_description.key)

    @property
    def native_value(self) -> float | str | None:
        """Return the native value of the sensor."""
        values = self.coordinator.data.get("values", {})
        if self.entity_description.key in {"probe1_temp", "probe2_temp"}:
            raw = values.get("ffe4")
            if raw is None:
                return None
            probe1, probe2 = _parse_ffe4(raw)
            return probe1 if self.entity_description.key == "probe1_temp" else probe2

        raw = values.get(self.entity_description.key)
        if raw is None:
            return None
        if self.entity_description.key in ASCII_CHARACTERISTICS:
            try:
                decoded = bytes.fromhex(raw).decode("ascii", errors="ignore")
            except ValueError:
                return raw
            return decoded.replace("\x00", "").strip() or raw
        return raw
