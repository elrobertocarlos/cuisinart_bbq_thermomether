"""Adds config flow for Cuisinart Easy Connect."""

from __future__ import annotations

from typing import TYPE_CHECKING

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.components import bluetooth
from homeassistant.const import CONF_ADDRESS, CONF_NAME
from homeassistant.helpers import selector

from .const import (
    BASE_BLUETOOTH_UUID,
    DOMAIN,
    LOCAL_NAME_PREFIXES,
    SERVICE_UUIDS,
    SHORT_SERVICE_UUIDS,
)

if TYPE_CHECKING:
    from homeassistant.components.bluetooth import BluetoothServiceInfoBleak

SHORT_UUID_LENGTH = 4


def _normalize_service_uuids(service_uuids: list[str]) -> set[str]:
    normalized: set[str] = set()
    for uuid in service_uuids:
        lower = uuid.lower()
        normalized.add(lower)
        if lower.startswith("0000") and lower.endswith("-0000-1000-8000-00805f9b34fb"):
            normalized.add(lower[4:8])
        elif len(lower) == SHORT_UUID_LENGTH:
            normalized.add(BASE_BLUETOOTH_UUID.format(lower))
    return normalized


def _matches_device(name: str | None, service_uuids: list[str]) -> bool:
    normalized = _normalize_service_uuids(service_uuids)
    if normalized & (SERVICE_UUIDS | SHORT_SERVICE_UUIDS):
        return True
    if not name:
        return False
    lower_name = name.lower()
    return any(lower_name.startswith(prefix) for prefix in LOCAL_NAME_PREFIXES)


class CuisinartEasyConnectFlowHandler(config_entries.ConfigFlow, domain=DOMAIN):
    """Config flow for Cuisinart Easy Connect."""

    VERSION = 1
    _discovery_info: BluetoothServiceInfoBleak | None = None

    async def async_step_bluetooth(
        self,
        discovery_info: BluetoothServiceInfoBleak,
    ) -> config_entries.ConfigFlowResult:
        """Handle a Bluetooth discovery flow."""
        if not _matches_device(
            discovery_info.name,
            discovery_info.service_uuids or [],
        ):
            return self.async_abort(reason="not_supported")

        await self.async_set_unique_id(discovery_info.address)
        self._abort_if_unique_id_configured()

        self._discovery_info = discovery_info
        self.context["title_placeholders"] = {
            "name": discovery_info.name or discovery_info.address,
        }

        return self.async_show_form(
            step_id="confirm",
            data_schema=vol.Schema({}),
            description_placeholders={
                "name": discovery_info.name or discovery_info.address,
            },
        )

    async def async_step_confirm(
        self,
        user_input: dict | None = None,
    ) -> config_entries.ConfigFlowResult:
        """Confirm adding a discovered device."""
        if self._discovery_info is None:
            return self.async_abort(reason="not_supported")

        if user_input is None:
            return self.async_show_form(
                step_id="confirm",
                data_schema=vol.Schema({}),
                description_placeholders={
                    "name": self._discovery_info.name or self._discovery_info.address,
                },
            )

        return self.async_create_entry(
            title=self._discovery_info.name or self._discovery_info.address,
            data={
                CONF_ADDRESS: self._discovery_info.address,
                CONF_NAME: self._discovery_info.name or self._discovery_info.address,
            },
        )

    async def async_step_user(
        self,
        user_input: dict | None = None,
    ) -> config_entries.ConfigFlowResult:
        """Handle a flow initialized by the user."""
        errors: dict[str, str] = {}
        if user_input is not None:
            address = user_input[CONF_ADDRESS]
            await self.async_set_unique_id(address)
            self._abort_if_unique_id_configured()

            return self.async_create_entry(
                title=user_input.get(CONF_NAME) or address,
                data={
                    CONF_ADDRESS: address,
                    CONF_NAME: user_input.get(CONF_NAME) or address,
                },
            )

        discovered = bluetooth.async_discovered_service_info(self.hass)
        device_options = [
            selector.SelectOptionDict(
                value=info.address,
                label=f"{info.name or info.address} ({info.address})",
            )
            for info in discovered
            if _matches_device(info.name, info.service_uuids or [])
        ]

        if device_options:
            address_selector = selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=device_options,
                    mode=selector.SelectSelectorMode.DROPDOWN,
                ),
            )
        else:
            address_selector = selector.TextSelector(
                selector.TextSelectorConfig(
                    type=selector.TextSelectorType.TEXT,
                ),
            )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_ADDRESS): address_selector,
                    vol.Optional(CONF_NAME): selector.TextSelector(
                        selector.TextSelectorConfig(
                            type=selector.TextSelectorType.TEXT,
                        ),
                    ),
                }
            ),
            errors=errors,
        )
