"""Cuisinart Easy Connect BBQ Thermometer integration."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.const import CONF_ADDRESS, CONF_NAME, Platform
from homeassistant.loader import async_get_loaded_integration

from .ble import CuisinartEasyConnectBleClient
from .const import DEFAULT_SCAN_INTERVAL, DOMAIN, LOGGER
from .coordinator import CuisinartEasyConnectDataUpdateCoordinator
from .data import CuisinartEasyConnectData

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

    from .data import CuisinartEasyConnectConfigEntry

PLATFORMS: list[Platform] = [Platform.BINARY_SENSOR, Platform.SENSOR]


# https://developers.home-assistant.io/docs/config_entries_index/#setting-up-an-entry
async def async_setup_entry(
    hass: HomeAssistant,
    entry: CuisinartEasyConnectConfigEntry,
) -> bool:
    """Set up this integration using UI."""
    client = CuisinartEasyConnectBleClient(
        hass=hass,
        address=entry.data[CONF_ADDRESS],
        logger=LOGGER,
    )
    coordinator = CuisinartEasyConnectDataUpdateCoordinator(
        hass=hass,
        logger=LOGGER,
        name=DOMAIN,
        update_interval=DEFAULT_SCAN_INTERVAL,
        client=client,
    )
    coordinator.config_entry = entry
    entry.runtime_data = CuisinartEasyConnectData(
        address=entry.data[CONF_ADDRESS],
        name=entry.data.get(CONF_NAME) or entry.title,
        client=client,
        integration=async_get_loaded_integration(hass, entry.domain),
        coordinator=coordinator,
    )

    # https://developers.home-assistant.io/docs/integration_fetching_data#coordinated-single-api-poll-for-data-for-all-entities
    await coordinator.async_config_entry_first_refresh()

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))

    return True


async def async_unload_entry(
    hass: HomeAssistant,
    entry: CuisinartEasyConnectConfigEntry,
) -> bool:
    """Handle removal of an entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        await entry.runtime_data.client.async_disconnect()
    return unload_ok


async def async_reload_entry(
    hass: HomeAssistant,
    entry: CuisinartEasyConnectConfigEntry,
) -> None:
    """Reload config entry."""
    await hass.config_entries.async_reload(entry.entry_id)
