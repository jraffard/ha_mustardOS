"""Binary sensors for MustardOS."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import MustardOSData
from .const import (
    CONF_STORAGE_ALERT,
    CONF_STORAGE_WARNING,
    CONF_TEMPERATURE_ALERT,
    DEFAULT_STORAGE_ALERT,
    DEFAULT_STORAGE_WARNING,
    DEFAULT_TEMPERATURE_ALERT,
)
from .coordinator import MustardOSConfigEntry, MustardOSCoordinator
from .entity import MustardOSEntity


@dataclass(frozen=True, kw_only=True)
class MustardOSBinaryDescription(BinarySensorEntityDescription):
    """Describe a binary sensor."""

    value_fn: Callable[[MustardOSData], bool | None]


def _charging(data: MustardOSData) -> bool | None:
    value = data.status.get("battery", {}).get("charging")
    return None if value is None else bool(value)


def _temperature(data: MustardOSData) -> float | None:
    value = data.detail.get("runtime", {}).get("temperature")
    return None if value is None else value / 1000


def _storage_used(data: MustardOSData) -> list[float]:
    """Used share, in percent, of each storage device that reports a size."""
    return [
        item["used"] / item["total"] * 100
        for item in data.status.get("storage") or []
        if item.get("total")
    ]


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
            MustardOSOverheating(coordinator),
            MustardOSStorageFull(coordinator),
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


class MustardOSOverheating(MustardOSEntity, BinarySensorEntity):
    """On when the console runs hotter than the alert threshold."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_translation_key = "overheating"

    def __init__(self, coordinator: MustardOSCoordinator) -> None:
        """Initialise the sensor."""
        super().__init__(coordinator, "overheating")

    @property
    def threshold(self) -> float:
        """Temperature in °C above which the alert is on."""
        return self.coordinator.config_entry.options.get(
            CONF_TEMPERATURE_ALERT, DEFAULT_TEMPERATURE_ALERT
        )

    @property
    def is_on(self) -> bool | None:
        """Return the state."""
        if not self.coordinator.data:
            return None
        if (temp := _temperature(self.coordinator.data)) is None:
            return None
        return temp > self.threshold

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the threshold the card needs."""
        return {"threshold": self.threshold}


class MustardOSStorageFull(MustardOSEntity, BinarySensorEntity):
    """On when a storage device is above the alert threshold."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_translation_key = "storage_full"

    def __init__(self, coordinator: MustardOSCoordinator) -> None:
        """Initialise the sensor."""
        super().__init__(coordinator, "storage_full")

    @property
    def warning_threshold(self) -> float:
        """Share used, in percent, from which the card shows a warning."""
        return self.coordinator.config_entry.options.get(
            CONF_STORAGE_WARNING, DEFAULT_STORAGE_WARNING
        )

    @property
    def alert_threshold(self) -> float:
        """Share used, in percent, above which the alert is on."""
        return self.coordinator.config_entry.options.get(
            CONF_STORAGE_ALERT, DEFAULT_STORAGE_ALERT
        )

    @property
    def is_on(self) -> bool | None:
        """Return the state."""
        if not self.coordinator.data:
            return None
        used = _storage_used(self.coordinator.data)
        return any(share > self.alert_threshold for share in used)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the thresholds the card needs."""
        return {
            "warning_threshold": self.warning_threshold,
            "alert_threshold": self.alert_threshold,
        }
