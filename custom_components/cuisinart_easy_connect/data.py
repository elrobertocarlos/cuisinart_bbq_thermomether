"""Custom types for Cuisinart Easy Connect."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.loader import Integration

    from .ble import CuisinartEasyConnectBleClient
    from .coordinator import CuisinartEasyConnectDataUpdateCoordinator


type CuisinartEasyConnectConfigEntry = ConfigEntry[CuisinartEasyConnectData]


@dataclass
class CuisinartEasyConnectData:
    """Data for the Cuisinart Easy Connect integration."""

    address: str
    name: str
    client: CuisinartEasyConnectBleClient
    coordinator: CuisinartEasyConnectDataUpdateCoordinator
    integration: Integration
