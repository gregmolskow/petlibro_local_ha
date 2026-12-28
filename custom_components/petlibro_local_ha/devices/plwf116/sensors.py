"""Sensor platform for Petlibro integration."""

from datetime import UTC, datetime
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE

from ...coordinator import PetlibroCoordinator
from ..plbase.coordinator_entity import (
    PetlibroCoordinatorEntityBase,
)
from .ha_plwf116 import PLWF116


class PLWF116StatusSensor(PetlibroCoordinatorEntityBase, SensorEntity):  # pyright: ignore[reportIncompatibleVariableOverride]
    """Sensor showing current device status/state."""

    _attr_has_entity_name = True
    _attr_icon = "mdi:information-outline"

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.data['petlibro_serial_number']}_status"
        self._attr_name = f"{entry.data['petlibro_device_name']} Status"

    def _handle_coordinator_update(self) -> None:
        super()._handle_coordinator_update()
        self._attr_native_value = self._get_native_value
        self._attr_extra_state_attributes = self._get_extra_state_attributes
        self._attr_icon = self._icon

    @property
    def _get_native_value(self):
        """Return the state of the sensor."""
        if not self.coordinator.data:
            return "Unknown"

        # Check various states in priority order
        if not self.coordinator.data.get("is_online", False):
            return "Offline"
        if self.coordinator.data.get("is_low_water", False):
            return "Empty"
        if self.coordinator.data.get("is_low_water_warning", False):
            return "Low Water"
        if self.coordinator.data.get("needs_filter_replacement", False):
            return "Replace Filter"
        return "Idle"

    @property
    def _icon(self):
        """Return icon based on state."""
        if not self.coordinator.data:
            return "mdi:help-circle-outline"

        status = self._get_native_value
        icon_map = {
            "Offline": "mdi:cloud-off-outline",
            "Replace Filter": "mdi:liquid-spot",
            "Empty": "mdi:bowl-outline",
            "Low Water": "mdi:water-alert",
            "Idle": "mdi:bowl",
        }
        return icon_map.get(status, "mdi:information-outline")

    @property
    def _get_extra_state_attributes(self):
        """Return additional state attributes."""
        if not self.coordinator.data:
            return {}

        return {
            "online": self.coordinator.data.get("is_online", False),
            "is_low_water": self.coordinator.data.get("is_low_water", False),
            "is_low_water_warning": self.coordinator.data.get(
                "is_low_water_warning", False
            ),
            "error_code": self.coordinator.data.get("error_code", "none"),
        }


class PLWF116WaterLevelRawSensor(PetlibroCoordinatorEntityBase, SensorEntity):  # pyright: ignore[reportIncompatibleVariableOverride]
    """Sensor showing current device status/state."""

    _attr_has_entity_name = True
    _attr_icon = "mdi:information-outline"
    _attr_device_class = SensorDeviceClass.WATER
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
        device: PLWF116,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._attr_unique_id = (
            f"{entry.data['petlibro_serial_number']}_water_level_raw"
        )
        self._attr_name = (
            f"{entry.data['petlibro_device_name']} Raw Water Level"
        )
        self._device: PLWF116 = device

    def _handle_coordinator_update(self) -> None:
        super()._handle_coordinator_update()
        self._attr_native_value = self._get_native_value
        self._attr_icon = self._icon

    @property
    def _get_native_value(self) -> float:
        """Return the state of the sensor."""
        return self.coordinator.data.get("water_weight", -1)

    @property
    def _icon(self):
        """Return icon based on state."""
        return "mdi:help-circle-outline"


class PLWF116WaterLevelSensor(PetlibroCoordinatorEntityBase, SensorEntity):  # pyright: ignore[reportIncompatibleVariableOverride]
    """Sensor showing current device status/state."""

    _attr_has_entity_name = True
    _attr_icon = "mdi:information-outline"
    _attr_device_class = SensorDeviceClass.WATER
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
        device: PLWF116,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._attr_unique_id = (
            f"{entry.data['petlibro_serial_number']}_water_level"
        )
        self._attr_name = f"{entry.data['petlibro_device_name']} Water Level"
        self._device: PLWF116 = device

    def _handle_coordinator_update(self) -> None:
        super()._handle_coordinator_update()
        self._attr_native_value = self._get_native_value
        self._attr_extra_state_attributes = self._get_extra_state_attributes
        self._attr_icon = self._icon

    @property
    def _get_native_value(self) -> float:
        """Return the state of the sensor."""
        return self.coordinator.data.get("water_weight_percent", -1)

    @property
    def _icon(self):
        """Return icon based on state."""
        if not self.coordinator.data:
            return "mdi:help-circle-outline"

        status = self._get_native_value
        if status < self._device._empty_threshold:
            return "mdi:bowl-outline"
        if status < self._device._low_threshold:
            return "mdi:water-alert"
        return "mdi:bowl"

    @property
    def _get_extra_state_attributes(self):
        """Return additional state attributes."""
        if not self.coordinator.data:
            return {}

        return {
            "online": self.coordinator.data.get("is_online", False),
        }


class PLWF116FilterReplacementSensor(  # pyright: ignore[reportIncompatibleVariableOverride]
    PetlibroCoordinatorEntityBase, SensorEntity
):
    """Read-only sensor showing when the next filter replacement is due."""

    _attr_has_entity_name = True
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_icon = "mdi:calendar-clock"

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the filter replacement sensor."""
        super().__init__(coordinator)
        self._attr_unique_id = (
            f"{entry.data['petlibro_serial_number']}_next_filter_replacement"
        )
        self._attr_name = (
            f"{entry.data['petlibro_device_name']} Next Filter Replacement"
        )

    def _handle_coordinator_update(self) -> None:
        super()._handle_coordinator_update()
        dt = self._get_native_value
        self._attr_native_value = dt
        self._attr_extra_state_attributes = self._get_extra_state_attributes(dt)

    @property
    def _get_native_value(self) -> datetime | None:
        """Return the UTC datetime when the next filter replacement is due."""
        if not self.coordinator.data:
            return None
        ts = self.coordinator.data.get("filter_next_replacement_timestamp")
        if ts is None or ts <= 0:
            return None
        seconds = ts / 1000 if ts > 1_000_000_000_000 else ts  # noqa: PLR2004
        return datetime.fromtimestamp(seconds, tz=UTC)

    def _get_extra_state_attributes(
        self, dt: datetime | None
    ) -> dict[str, Any]:
        """Return additional filter status attributes."""
        if not self.coordinator.data:
            return {}

        days_remaining = (
            max(0, round((dt - datetime.now(UTC)).total_seconds() / 86400))
            if dt is not None
            else None
        )
        return {
            "needs_filter_replacement": self.coordinator.data.get(
                "needs_filter_replacement", False
            ),
            "days_remaining": days_remaining,
        }
