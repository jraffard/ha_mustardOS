"""Config flow for MustardOS."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_HOST
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import format_mac
from homeassistant.helpers.service_info.dhcp import DhcpServiceInfo

from .api import MustardOSClient, MustardOSError
from .const import CONF_MAC, CONF_MODEL, CONF_SERIAL, DOMAIN


class MustardOSConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add a console by address or by network discovery."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialise the flow."""
        self._data: dict[str, Any] = {}

    async def _async_read(self, host: str) -> None:
        """Identify the console at an address."""
        client = MustardOSClient(async_get_clientsession(self.hass), host)
        data = await client.async_get_data()
        serial = data.detail["system"].get("serial")
        if not serial:
            raise MustardOSError("The console gives no serial number")
        mac = data.detail.get("network", {}).get("mac")
        self._data = {
            CONF_HOST: host,
            CONF_SERIAL: serial,
            CONF_MODEL: data.status["device"].get("name") or "MustardOS",
            CONF_MAC: format_mac(mac) if mac else None,
        }
        await self.async_set_unique_id(serial)

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the address."""
        errors: dict[str, str] = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip().removeprefix("http://").rstrip("/")
            try:
                await self._async_read(host)
            except MustardOSError:
                errors["base"] = "cannot_connect"
            else:
                self._abort_if_unique_id_configured(updates={CONF_HOST: host})
                return self._create()
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema({vol.Required(CONF_HOST): str}), user_input
            ),
            errors=errors,
        )

    async def async_step_dhcp(
        self, discovery_info: DhcpServiceInfo
    ) -> ConfigFlowResult:
        """Handle a console seen on the network, or its new address."""
        try:
            await self._async_read(discovery_info.ip)
        except MustardOSError:
            return self.async_abort(reason="cannot_connect")
        self._abort_if_unique_id_configured(updates={CONF_HOST: discovery_info.ip})
        self.context["title_placeholders"] = {"name": self._data[CONF_MODEL]}
        return await self.async_step_confirm()

    async def async_step_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Confirm a discovered console."""
        if user_input is not None:
            return self._create()
        self._set_confirm_only()
        return self.async_show_form(
            step_id="confirm",
            description_placeholders={
                "model": self._data[CONF_MODEL],
                "host": self._data[CONF_HOST],
            },
        )

    def _create(self) -> ConfigFlowResult:
        return self.async_create_entry(title=self._data[CONF_MODEL], data=self._data)
