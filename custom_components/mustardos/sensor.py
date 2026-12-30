"""Sensors for MustardOS."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
    EntityCategory,
    UnitOfElectricPotential,
    UnitOfInformation,
    UnitOfTemperature,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import MustardOSData
from .coordinator import MustardOSConfigEntry, MustardOSCoordinator
from .entity import MustardOSEntity

BOOT_TOLERANCE = timedelta(minutes=1)


@dataclass(frozen=True, kw_only=True)
class MustardOSSensorDescription(SensorEntityDescription):
    """Describe a sensor."""

    value_fn: Callable[[MustardOSData], Any]
    attributes_fn: Callable[[MustardOSData], dict[str, Any]] | None = None


def _top(data: MustardOSData) -> list[dict[str, Any]]:
    return data.status.get("activity", {}).get("top") or []


def _program(data: MustardOSData) -> str | None:
    """Return the current game, or the current menu module."""
    running = data.status.get("running", {})
    value = running.get("content") or running.get("module") or running.get("process")
    return str(value)[:255] if value else None


def _temperature(data: MustardOSData) -> float | None:
    value = data.detail.get("runtime", {}).get("temperature")
    return None if value is None else value / 1000


SENSORS = (
    MustardOSSensorDescription(
        key="battery",
        device_class=SensorDeviceClass.BATTERY,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.status.get("battery", {}).get("capacity"),
    ),
    MustardOSSensorDescription(
        key="battery_voltage",
        translation_key="battery_voltage",
        device_class=SensorDeviceClass.VOLTAGE,
        entity_category=EntityCategory.DIAGNOSTIC,
        native_unit_of_measurement=UnitOfElectricPotential.MILLIVOLT,
        suggested_unit_of_measurement=UnitOfElectricPotential.VOLT,
        suggested_display_precision=2,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.status.get("battery", {}).get("voltage"),
    ),
    MustardOSSensorDescription(
        key="running",
        translation_key="running",
        value_fn=_program,
    ),
    MustardOSSensorDescription(
        key="playtime",
        translation_key="playtime",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        suggested_unit_of_measurement=UnitOfTime.HOURS,
        suggested_display_precision=1,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=lambda d: d.status.get("activity", {}).get("total_time"),
    ),
    MustardOSSensorDescription(
        key="launches",
        translation_key="launches",
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=lambda d: d.status.get("activity", {}).get("launches"),
    ),
    MustardOSSensorDescription(
        key="titles",
        translation_key="titles",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.status.get("activity", {}).get("titles"),
    ),
    MustardOSSensorDescription(
        key="most_played",
        translation_key="most_played",
        value_fn=lambda d: _top(d)[0]["name"][:255] if _top(d) else None,
        attributes_fn=lambda d: {"top": _top(d)},
    ),
    MustardOSSensorDescription(
        key="temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        entity_category=EntityCategory.DIAGNOSTIC,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        suggested_display_precision=0,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_temperature,
    ),
    MustardOSSensorDescription(
        key="wifi_signal",
        device_class=SensorDeviceClass.SIGNAL_STRENGTH,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        native_unit_of_measurement=SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.detail.get("network", {}).get("signal"),
    ),
    MustardOSSensorDescription(
        key="version",
        translation_key="version",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: d.status["device"].get("version"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MustardOSConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the sensors."""
    coordinator = entry.runtime_data
    async_add_entities(
        [
            MustardOSLastBoot(coordinator),
            *(MustardOSSensor(coordinator, desc) for desc in SENSORS),
        ]
    )

    known: set[str] = set()

    @callback
    def add_storage() -> None:
        """Add the storage devices seen for the first time."""
        if not coordinator.data:
            return
        new = [
            item
            for item in coordinator.data.status.get("storage") or []
            if item["mount"] not in known
        ]
        known.update(item["mount"] for item in new)
        async_add_entities(
            entity
            for item in new
            for entity in (
                MustardOSStorage(coordinator, item, "used"),
                MustardOSStorage(coordinator, item, "free"),
            )
        )

    add_storage()
    entry.async_on_unload(coordinator.async_add_listener(add_storage))


class MustardOSSensor(MustardOSEntity, SensorEntity):
    """A sensor read from the console."""

    _unrecorded_attributes = frozenset({"top"})
    entity_description: MustardOSSensorDescription

    def __init__(
        self,
        coordinator: MustardOSCoordinator,
        description: MustardOSSensorDescription,
    ) -> None:
        """Initialise the sensor."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> Any:
        """Return the value."""
        if not self.coordinator.data:
            return None
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return the attributes."""
        if not self.coordinator.data or not self.entity_description.attributes_fn:
            return None
        return self.entity_description.attributes_fn(self.coordinator.data)


class MustardOSLastBoot(MustardOSEntity, SensorEntity):
    """When the console was started."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_translation_key = "last_boot"

    def __init__(self, coordinator: MustardOSCoordinator) -> None:
        """Initialise the sensor."""
        super().__init__(coordinator, "last_boot")
        self._boot: datetime | None = None

    @property
    def native_value(self) -> datetime | None:
        """Return the start time, ignoring changes of a few seconds."""
        if not self.coordinator.data:
            return None
        status = self.coordinator.data.status
        if status.get("epoch") is None or status.get("uptime") is None:
            return None
        boot = datetime.fromtimestamp(int(status["epoch"] - status["uptime"]), UTC)
        if self._boot is None or abs(boot - self._boot) > BOOT_TOLERANCE:
            self._boot = boot
        return self._boot


class MustardOSStorage(MustardOSEntity, SensorEntity):
    """Used share or free space of a storage device."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _unrecorded_attributes = frozenset({"label", "free_bytes"})

    def __init__(
        self, coordinator: MustardOSCoordinator, item: dict[str, Any], kind: str
    ) -> None:
        """Initialise the sensor."""
        self._mount = item["mount"]
        self._kind = kind
        super().__init__(coordinator, f"storage_{kind}_{self._mount}")
        self._attr_translation_key = f"storage_{kind}"
        self._attr_translation_placeholders = {"label": item["label"]}
        if kind == "used":
            self._attr_native_unit_of_measurement = PERCENTAGE
            self._attr_suggested_display_precision = 0
        else:
            self._attr_device_class = SensorDeviceClass.DATA_SIZE
            self._attr_native_unit_of_measurement = UnitOfInformation.BYTES
            self._attr_suggested_unit_of_measurement = UnitOfInformation.GIGABYTES
            self._attr_suggested_display_precision = 1

    @property
    def _item(self) -> dict[str, Any] | None:
        if not self.coordinator.data:
            return None
        for item in self.coordinator.data.status.get("storage") or []:
            if item["mount"] == self._mount:
                return item
        return None

    @property
    def available(self) -> bool:
        """Return False when the card was removed."""
        return super().available and self._item is not None

    @property
    def native_value(self) -> float | None:
        """Return the value."""
        if not (item := self._item) or not item.get("total"):
            return None
        if self._kind == "used":
            return round(item["used"] / item["total"] * 100, 1)
        return item["total"] - item["used"]

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return what the dashboard card needs."""
        if self._kind != "used" or not (item := self._item):
            return None
        return {"label": item["label"], "free_bytes": item["total"] - item["used"]}
