"""Config flow for MustardOS."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.const import CONF_HOST
from homeassistant.core import callback
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import format_mac
from homeassistant.helpers.service_info.dhcp import DhcpServiceInfo

from .api import MustardOSClient, MustardOSError
from .const import (
    CONF_MAC,
    CONF_MODEL,
    CONF_SERIAL,
    CONF_STORAGE_ALERT,
    CONF_STORAGE_WARNING,
    CONF_TEMPERATURE_ALERT,
    DEFAULT_STORAGE_ALERT,
    DEFAULT_STORAGE_WARNING,
    DEFAULT_TEMPERATURE_ALERT,
    DOMAIN,
)


class MustardOSOptionsFlow(OptionsFlow):
    """Set the alert thresholds of a console."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the thresholds."""
        errors: dict[str, str] = {}
        if user_input is not None:
            if user_input[CONF_STORAGE_WARNING] >= user_input[CONF_STORAGE_ALERT]:
                errors["base"] = "invalid_storage_thresholds"
            else:
                return self.async_create_entry(title="", data=user_input)
        options = self.config_entry.options
        number = selector.NumberSelectorConfig
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_TEMPERATURE_ALERT,
                    default=options.get(
                        CONF_TEMPERATURE_ALERT, DEFAULT_TEMPERATURE_ALERT
                    ),
                ): selector.NumberSelector(
                    number(
                        min=40, max=100, step=1, unit_of_measurement="°C", mode="box"
                    )
                ),
                vol.Required(
                    CONF_STORAGE_WARNING,
                    default=options.get(CONF_STORAGE_WARNING, DEFAULT_STORAGE_WARNING),
                ): selector.NumberSelector(
                    number(min=1, max=99, step=1, unit_of_measurement="%", mode="box")
                ),
                vol.Required(
                    CONF_STORAGE_ALERT,
                    default=options.get(CONF_STORAGE_ALERT, DEFAULT_STORAGE_ALERT),
                ): selector.NumberSelector(
                    number(min=1, max=100, step=1, unit_of_measurement="%", mode="box")
                ),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema, errors=errors)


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

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Return the options flow."""
        return MustardOSOptionsFlow()

    def _create(self) -> ConfigFlowResult:
        return self.async_create_entry(title=self._data[CONF_MODEL], data=self._data)
