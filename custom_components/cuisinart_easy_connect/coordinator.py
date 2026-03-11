"""DataUpdateCoordinator for Cuisinart Easy Connect."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import CHARACTERISTICS_READ

if TYPE_CHECKING:
    from .ble import CuisinartEasyConnectBleClient
    from .data import CuisinartEasyConnectConfigEntry


# https://developers.home-assistant.io/docs/integration_fetching_data#coordinated-single-api-poll-for-data-for-all-entities
class CuisinartEasyConnectDataUpdateCoordinator(DataUpdateCoordinator):
    """Class to manage fetching data from the BLE device."""

    config_entry: CuisinartEasyConnectConfigEntry

    def __init__(
        self,
        *args: Any,
        client: CuisinartEasyConnectBleClient,
        **kwargs: Any,
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(*args, **kwargs)
        self._client = client
        self._client.set_update_callback(self._handle_notify_update)

    def _handle_notify_update(self, values: dict[str, str]) -> None:
        """Handle notify updates from the BLE client."""
        self.async_set_updated_data(
            {
                "connected": self._client.is_connected,
                "values": values,
            }
        )

    async def _async_update_data(self) -> Any:
        """Update data via BLE."""
        try:
            values = await self._client.async_read_characteristics(CHARACTERISTICS_READ)
        except Exception as exception:  # pylint: disable=broad-except
            raise UpdateFailed(exception) from exception

        cached = self._client.get_cached_values()
        if cached:
            values = {**cached, **values}

        return {
            "connected": self._client.is_connected,
            "values": values,
        }
