"""Sensor platform for Petlibro integration."""

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from petlibro_local_ha.coordinator import PetlibroCoordinator
from petlibro_local_ha.devices.plbase.coordinator_entity import (
    PetlibroCoordinatorEntityBase,
)


class PetlibroRSSISensor(PetlibroCoordinatorEntityBase, SensorEntity):  # pyright: ignore[reportIncompatibleVariableOverride]
    """Sensor showing WiFi signal strength."""

    _attr_has_entity_name = True
    _attr_name = "WiFi Signal"
    _attr_device_class = SensorDeviceClass.SIGNAL_STRENGTH
    _attr_native_unit_of_measurement = "dBm"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:wifi"

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.data['petlibro_serial_number']}_rssi"
        self._device = coordinator.device

    def _handle_coordinator_update(self) -> None:
        super()._handle_coordinator_update()
        self._attr_native_value = self._get_native_value

    @property
    def _get_native_value(self):
        """Return the state of the sensor."""
        if not self.coordinator.data:
            return None
        return self.coordinator.data.get("rssi")
