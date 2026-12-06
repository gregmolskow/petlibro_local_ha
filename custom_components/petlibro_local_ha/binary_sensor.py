"""Binary sensor platform for Petlibro integration."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .shared_const import DOMAIN

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddEntitiesCallback

    from .coordinator import PetlibroCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Petlibro binary sensors from a config entry."""
    runtime_data = entry.runtime_data
    coordinator: PetlibroCoordinator = runtime_data["coordinator"]
    device_type: str = runtime_data.get("device_type", "feeder")

    entities: list[BinarySensorEntity] = []

    if device_type == "fountain":
        entities.append(PLWF116OnBatteryBinarySensor(coordinator, entry))

    if entities:
        async_add_entities(entities, update_before_add=True)


class PLWF116OnBatteryBinarySensor(CoordinatorEntity, BinarySensorEntity):
    """Binary sensor indicating whether the fountain is running on battery power."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the on-battery binary sensor."""
        super().__init__(coordinator)
        self._device = coordinator.device
        self._attr_unique_id = (
            f"{entry.data['petlibro_serial_number']}_on_battery"
        )
        self._attr_name = f"{entry.data['petlibro_device_name']} On Battery"

    @property
    def is_on(self) -> bool:
        """Return True if the fountain is running on battery power."""
        if not self.coordinator.data:
            return False
        return bool(self.coordinator.data.get("is_on_battery", False))

    @property
    def icon(self) -> str:
        """Return icon based on power source."""
        return "mdi:battery" if self.is_on else "mdi:power-plug"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return additional power attributes."""
        if not self.coordinator.data:
            return {}

        return {
            "battery_state": self.coordinator.data.get("battery_state", ""),
            "battery_level": self.coordinator.data.get("battery_level"),
        }

    @property
    def available(self) -> bool:
        """Return if entity is available."""
        return self.coordinator.last_update_success

    @property
    def device_info(self) -> dict[str, Any]:
        """Return device information for device registry."""
        return {
            "identifiers": {(DOMAIN, self._device.serial_number)},
            "name": self._device.name,
            "manufacturer": self._device.manufacturer,
            "model": self._device.model,
            "sw_version": (
                self._device._startup_info.softwareVersion
                if self._device._startup_info.softwareVersion
                else None
            ),
        }
