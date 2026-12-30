"""Data update coordinator for MustardOS."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import MustardOSClient, MustardOSData, MustardOSError
from .const import CONF_SERIAL, DOMAIN, LOGGER, SCAN_INTERVAL

type MustardOSConfigEntry = ConfigEntry[MustardOSCoordinator]


class MustardOSCoordinator(DataUpdateCoordinator[MustardOSData]):
    """Poll one console."""

    config_entry: MustardOSConfigEntry

    def __init__(self, hass: HomeAssistant, entry: MustardOSConfigEntry) -> None:
        """Initialise the coordinator."""
        super().__init__(
            hass,
            LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=SCAN_INTERVAL,
        )
        self.client = MustardOSClient(
            async_get_clientsession(hass), entry.data[CONF_HOST]
        )

    async def _async_update_data(self) -> MustardOSData:
        try:
            data = await self.client.async_get_data()
        except MustardOSError as err:
            raise UpdateFailed(str(err)) from err
        # The address may have been given to another console in the meantime.
        if data.detail["system"].get("serial") != self.config_entry.data[CONF_SERIAL]:
            raise UpdateFailed("Another console answers at this address")
        return data
