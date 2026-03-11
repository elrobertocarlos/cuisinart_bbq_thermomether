"""Binary sensor platform for Cuisinart Easy Connect."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)

from .entity import CuisinartEasyConnectEntity

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddEntitiesCallback

    from .coordinator import CuisinartEasyConnectDataUpdateCoordinator
    from .data import CuisinartEasyConnectConfigEntry

ENTITY_DESCRIPTIONS = (
    BinarySensorEntityDescription(
        key="connection",
        name="Connection",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,  # noqa: ARG001 Unused function argument: `hass`
    entry: CuisinartEasyConnectConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the binary_sensor platform."""
    async_add_entities(
        CuisinartEasyConnectBinarySensor(
            coordinator=entry.runtime_data.coordinator,
            entity_description=entity_description,
        )
        for entity_description in ENTITY_DESCRIPTIONS
    )


class CuisinartEasyConnectBinarySensor(
    CuisinartEasyConnectEntity,
    BinarySensorEntity,
):
    """Cuisinart Easy Connect binary sensor class."""

    def __init__(
        self,
        coordinator: CuisinartEasyConnectDataUpdateCoordinator,
        entity_description: BinarySensorEntityDescription,
    ) -> None:
        """Initialize the binary_sensor class."""
        self.entity_description = entity_description
        super().__init__(coordinator, entity_description.key)

    @property
    def is_on(self) -> bool:
        """Return true if the binary_sensor is on."""
        return bool(self.coordinator.data.get("connected"))
