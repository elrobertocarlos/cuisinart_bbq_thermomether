"""BLE client for the Cuisinart Easy Connect thermometer."""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING, Any

from bleak.exc import BleakError
from bleak_retry_connector import (
    BleakClientWithServiceCache,
    establish_connection,
)
from homeassistant.components import bluetooth
from homeassistant.util import dt as dt_util

from .const import CHARACTERISTICS_NOTIFY, LOGGER

if TYPE_CHECKING:
    from collections.abc import Callable

    from bleak.backends.characteristic import BleakGATTCharacteristic
    from homeassistant.core import HomeAssistant

_CONNECT_TIMEOUT = 10
_READ_TIMEOUT = 5


class CuisinartEasyConnectBleClient:
    """Simple BLE client wrapper for the thermometer."""

    def __init__(self, hass: HomeAssistant, address: str, logger: Any = LOGGER) -> None:
        """Initialize the BLE client."""
        self._hass = hass
        self._address = address
        self._logger = logger
        self._client: BleakClientWithServiceCache | None = None
        self._connected = False
        self._notify_started = False
        self._cached_values: dict[str, str] = {}
        self._update_callback: Callable[[dict[str, str]], None] | None = None

    @property
    def is_connected(self) -> bool:
        """Return connection state."""
        return self._connected

    async def async_disconnect(self) -> None:
        """Disconnect from the device if connected."""
        if self._client is None:
            return

        try:
            await self._client.disconnect()
        except BleakError as err:
            self._logger.debug("BLE disconnect failed: %s", err)
        finally:
            self._connected = False
            self._client = None
            self._notify_started = False

    async def async_read_characteristics(self, uuids: set[str]) -> dict[str, str]:
        """Read a set of characteristics and return hex strings."""
        await self._async_connect()
        await self._async_start_notify()

        values: dict[str, str] = {}
        if self._client is None:
            return values

        for uuid in uuids:
            try:
                raw = await asyncio.wait_for(
                    self._client.read_gatt_char(uuid),
                    timeout=_READ_TIMEOUT,
                )
            except (TimeoutError, BleakError) as err:
                self._logger.debug("BLE read failed for %s: %s", uuid, err)
                continue
            values[uuid] = raw.hex(" ")

        if values:
            self._cached_values.update(values)
        return values

    def get_cached_values(self) -> dict[str, str]:
        """Return cached values from read/notify updates."""
        return dict(self._cached_values)

    def set_update_callback(self, callback: Callable[[dict[str, str]], None]) -> None:
        """Set a callback for notify-driven updates."""
        self._update_callback = callback

    async def _async_connect(self) -> None:
        """Connect to the BLE device if needed."""
        if self._client and self._client.is_connected:
            self._connected = True
            return

        ble_device = bluetooth.async_ble_device_from_address(
            self._hass,
            self._address,
        )
        if ble_device is None:
            self._connected = False
            msg = f"Device not found: {self._address}"
            raise BleakError(msg)

        self._client = await establish_connection(
            BleakClientWithServiceCache,
            ble_device,
            self._address,
            max_attempts=1,
            timeout=_CONNECT_TIMEOUT,
        )
        await asyncio.sleep(0)
        self._connected = True
        self._logger.debug("Connected at %s", dt_util.now().isoformat())

    async def _async_start_notify(self) -> None:
        """Start notifications for supported characteristics."""
        if self._notify_started or self._client is None:
            return

        for uuid in CHARACTERISTICS_NOTIFY:
            try:
                await self._client.start_notify(uuid, self._build_notify_handler(uuid))
            except BleakError as err:
                self._logger.debug("BLE notify start failed for %s: %s", uuid, err)
                continue

        self._notify_started = True

    def _build_notify_handler(
        self, uuid: str
    ) -> Callable[[BleakGATTCharacteristic, bytearray], None]:
        """Create a notification handler for a UUID."""

        def _handler(_: BleakGATTCharacteristic, data: bytearray) -> None:
            self._cached_values[uuid] = bytes(data).hex(" ")
            if self._update_callback is not None:
                self._hass.loop.call_soon_threadsafe(
                    self._update_callback,
                    self.get_cached_values(),
                )

        return _handler
