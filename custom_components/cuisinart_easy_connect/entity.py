"""Base entity for Cuisinart Easy Connect."""

from __future__ import annotations

from homeassistant.helpers.device_registry import CONNECTION_BLUETOOTH, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import MANUFACTURER, MODEL
from .coordinator import CuisinartEasyConnectDataUpdateCoordinator


class CuisinartEasyConnectEntity(
    CoordinatorEntity[CuisinartEasyConnectDataUpdateCoordinator]
):
    """Base entity for the Cuisinart Easy Connect integration."""

    def __init__(
        self,
        coordinator: CuisinartEasyConnectDataUpdateCoordinator,
        unique_id_suffix: str,
    ) -> None:
        """Initialize."""
        super().__init__(coordinator)
        address = coordinator.config_entry.runtime_data.address
        name = coordinator.config_entry.runtime_data.name
        self._attr_unique_id = f"{address}-{unique_id_suffix}"
        self._attr_device_info = DeviceInfo(
            identifiers={
                (
                    coordinator.config_entry.domain,
                    address,
                ),
            },
            connections={(CONNECTION_BLUETOOTH, address)},
            name=name,
            manufacturer=MANUFACTURER,
            model=MODEL,
        )
