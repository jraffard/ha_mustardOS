"""Binary sensors for MustardOS."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import MustardOSData
from .coordinator import MustardOSConfigEntry, MustardOSCoordinator
from .entity import MustardOSEntity


@dataclass(frozen=True, kw_only=True)
class MustardOSBinaryDescription(BinarySensorEntityDescription):
    """Describe a binary sensor."""

    value_fn: Callable[[MustardOSData], bool | None]


def _charging(data: MustardOSData) -> bool | None:
    value = data.status.get("battery", {}).get("charging")
    return None if value is None else bool(value)


BINARY_SENSORS = (
    MustardOSBinaryDescription(
        key="charging",
        device_class=BinarySensorDeviceClass.BATTERY_CHARGING,
        value_fn=_charging,
    ),
    MustardOSBinaryDescription(
        key="playing",
        translation_key="playing",
        value_fn=lambda data: bool(data.status.get("running", {}).get("content")),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MustardOSConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the binary sensors."""
    coordinator = entry.runtime_data
    async_add_entities(
        [
            MustardOSOnline(coordinator),
            *(MustardOSBinarySensor(coordinator, desc) for desc in BINARY_SENSORS),
        ]
    )


class MustardOSOnline(MustardOSEntity, BinarySensorEntity):
    """Whether the console answers; stays available when it does not."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: MustardOSCoordinator) -> None:
        """Initialise the sensor."""
        super().__init__(coordinator, "online")

    @property
    def available(self) -> bool:
        """Always available."""
        return True

    @property
    def is_on(self) -> bool:
        """Return whether the last reading succeeded."""
        return self.coordinator.last_update_success


class MustardOSBinarySensor(MustardOSEntity, BinarySensorEntity):
    """A binary sensor read from the console."""

    entity_description: MustardOSBinaryDescription

    def __init__(
        self,
        coordinator: MustardOSCoordinator,
        description: MustardOSBinaryDescription,
    ) -> None:
        """Initialise the sensor."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def is_on(self) -> bool | None:
        """Return the state."""
        if not self.coordinator.data:
            return None
        return self.entity_description.value_fn(self.coordinator.data)
