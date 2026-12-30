"""The MustardOS integration."""

from __future__ import annotations

from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .const import DOMAIN
from .coordinator import MustardOSConfigEntry, MustardOSCoordinator

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
PLATFORMS = [Platform.BINARY_SENSOR, Platform.SENSOR]
CARD_URL = "/mustardos/mustardos-card.js"


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the dashboard cards and load them in the frontend."""
    card = Path(__file__).parent / "www" / "mustardos-card.js"
    await hass.http.async_register_static_paths(
        [StaticPathConfig(CARD_URL, str(card), False)]
    )
    integration = await async_get_integration(hass, DOMAIN)
    add_extra_js_url(hass, f"{CARD_URL}?v={integration.version}")
    return True


async def async_setup_entry(hass: HomeAssistant, entry: MustardOSConfigEntry) -> bool:
    """Set up a console."""
    coordinator = MustardOSCoordinator(hass, entry)
    # A handheld is often switched off: a failed first reading must not
    # prevent the setup, the entities then simply show as unavailable.
    await coordinator.async_refresh()
    entry.runtime_data = coordinator
    entry.async_on_unload(entry.add_update_listener(_async_options_updated))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def _async_options_updated(
    hass: HomeAssistant, entry: MustardOSConfigEntry
) -> None:
    """Apply new alert thresholds at once."""
    await entry.runtime_data.async_request_refresh()


async def async_unload_entry(hass: HomeAssistant, entry: MustardOSConfigEntry) -> bool:
    """Unload a console."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
