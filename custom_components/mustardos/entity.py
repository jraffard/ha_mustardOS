"""Base entity for MustardOS."""

from __future__ import annotations

from homeassistant.const import CONF_HOST
from homeassistant.helpers.device_registry import CONNECTION_NETWORK_MAC, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_MAC, CONF_MODEL, CONF_SERIAL, DOMAIN
from .coordinator import MustardOSCoordinator


class MustardOSEntity(CoordinatorEntity[MustardOSCoordinator]):
    """An entity attached to a console."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: MustardOSCoordinator, key: str) -> None:
        """Initialise the entity."""
        super().__init__(coordinator)
        entry = coordinator.config_entry
        serial = entry.data[CONF_SERIAL]
        self._attr_unique_id = f"{serial}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, serial)},
            name=entry.title,
            manufacturer="MustardOS",
            model=entry.data[CONF_MODEL],
            serial_number=serial,
            configuration_url=f"http://{entry.data[CONF_HOST]}",
        )
        if mac := entry.data.get(CONF_MAC):
            self._attr_device_info["connections"] = {(CONNECTION_NETWORK_MAC, mac)}
        if coordinator.data:
            self._attr_device_info["sw_version"] = coordinator.data.status[
                "device"
            ].get("version")
