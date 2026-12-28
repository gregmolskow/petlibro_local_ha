"""Sensor platform for Petlibro integration."""

from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE
from petlibro_local_ha.coordinator import PetlibroCoordinator
from petlibro_local_ha.devices.plbase.coordinator_entity import (
    PetlibroCoordinatorEntityBase,
)


class BatterySensor(PetlibroCoordinatorEntityBase, SensorEntity):  # pyright: ignore[reportIncompatibleVariableOverride]
    """Sensor showing the water fountain battery percentage."""

    _attr_has_entity_name = True
    _attr_device_class = SensorDeviceClass.BATTERY
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the battery sensor."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.data['petlibro_serial_number']}_battery"
        self._attr_name = "Battery Percentage"

    def _handle_coordinator_update(self) -> None:
        super()._handle_coordinator_update()
        self._attr_native_value = self._get_native_value
        self._attr_extra_state_attributes = self._get_extra_state_attributes

    @property
    def _get_native_value(self) -> int | None:
        """Return the battery level percentage."""
        if not self.coordinator.data:
            return None
        return self.coordinator.data.get("battery_level")

    @property
    def _get_extra_state_attributes(self) -> dict[str, Any]:
        """Return additional battery attributes."""
        if not self.coordinator.data:
            return {}

        return {
            "battery_state": self.coordinator.data.get("battery_state", ""),
            "on_battery": self.coordinator.data.get("is_on_battery", False),
        }
