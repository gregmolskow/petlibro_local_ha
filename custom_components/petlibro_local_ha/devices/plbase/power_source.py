"""Sensor platform for Petlibro integration."""

from typing import Any

from homeassistant.components.sensor import (
    SensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from petlibro_local_ha.coordinator import PetlibroCoordinator
from petlibro_local_ha.devices.plbase.coordinator_entity import (
    PetlibroCoordinatorEntityBase,
)


class PowerSourceSensor(PetlibroCoordinatorEntityBase, SensorEntity):  # pyright: ignore[reportIncompatibleVariableOverride]
    """Sensor showing whether the water fountain is powered by battery or wall."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the power source sensor."""
        super().__init__(coordinator)
        self._attr_unique_id = (
            f"{entry.data['petlibro_serial_number']}_power_source"
        )
        self._attr_name = "Power Source"

    def _handle_coordinator_update(self) -> None:
        super()._handle_coordinator_update()
        self._attr_native_value = self._get_native_value
        self._attr_extra_state_attributes = self._get_extra_state_attributes
        self._attr_icon = self._icon

    @property
    def _get_native_value(self) -> str | None:
        """Return 'battery' or 'wall'."""
        if not self.coordinator.data:
            return None
        return (
            "Battery"
            if self.coordinator.data.get("is_on_battery", False)
            else "Wall"
        )

    @property
    def _icon(self) -> str:
        """Return icon based on power source."""
        return (
            "mdi:battery"
            if self.native_value == "Battery"
            else "mdi:power-plug"
        )

    @property
    def _get_extra_state_attributes(self) -> dict[str, Any]:
        """Return additional power attributes."""
        if not self.coordinator.data:
            return {}

        return {
            "battery_state": self.coordinator.data.get("battery_state", ""),
            "battery_level": self.coordinator.data.get("battery_level"),
        }
