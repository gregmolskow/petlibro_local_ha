"""Switch platform for Petlibro integration."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .coordinator import PetlibroCoordinator
from .shared_const import _LOGGER, DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Petlibro switches."""
    runtime_data = entry.runtime_data
    coordinator: PetlibroCoordinator = runtime_data["coordinator"]
    device = runtime_data["device"]

    # Add switches for water fountain devices (PLWF116)
    if device.serial_number.upper().startswith("WF"):
        entities: list[SwitchEntity] = [
            PetlibroPumpSwitch(coordinator, entry, device),
            PetlibroMotionActivatedSwitch(coordinator, entry, device),
        ]
        async_add_entities(entities, update_before_add=True)


class _PetlibroFountainSwitchBase(CoordinatorEntity, SwitchEntity):
    """Shared base class for PLWF116 water fountain switches."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
        device: Any,
    ) -> None:
        """Initialize the switch entity."""
        super().__init__(coordinator)
        self._device = device

    @property
    def device_info(self) -> dict[str, Any]:
        """Return device information."""
        return {
            "identifiers": {(DOMAIN, self._device.serial_number)},
            "name": self._device.name,
            "manufacturer": self._device.manufacturer,
            "model": self._device.model,
        }

    @property
    def available(self) -> bool:
        """Return True if entity is available."""
        if not self.coordinator.data:
            return False
        return self.coordinator.data.get("is_online", False)


class PetlibroPumpSwitch(_PetlibroFountainSwitchBase):
    """Switch to control the water fountain pump."""

    _attr_name = "Pump"

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
        entry: ConfigEntry,
        device: Any,
    ) -> None:
        """Initialize the pump switch entity."""
        super().__init__(coordinator, device)
        self._attr_unique_id = f"{entry.data['petlibro_serial_number']}_pump"

    @property
    def icon(self) -> str:
        """Return the icon for the pump switch."""
        if self.is_on:
            return "mdi:pump"
        return "mdi:pump-off"

    @property
    def is_on(self) -> bool:
        """Return true if the pump is on."""
        if not self.coordinator.data:
            return False
        return self.coordinator.data.get("is_pump_running", False)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return extra state attributes."""
        if not self.coordinator.data:
            return {}

        return {
            "water_level": self.coordinator.data.get("water_weight_percent", 0),
            "is_low_water": self.coordinator.data.get("is_low_water", False),
            "needs_filter_replacement": self.coordinator.data.get(
                "needs_filter_replacement", False
            ),
            "use_water_type": self.coordinator.data.get("use_water_type"),
            "is_motion_activated": self.coordinator.data.get(
                "is_motion_activated", False
            ),
        }

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on the pump."""
        _LOGGER.info("Turning on pump")
        await self._device.start_pump()
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off the pump."""
        _LOGGER.info("Turning off pump")
        await self._device.stop_pump()
        await self.coordinator.async_request_refresh()


class PetlibroMotionActivatedSwitch(_PetlibroFountainSwitchBase):
    """Switch to toggle motion-activated (Smart) vs continuous pump mode."""

    _attr_name = "Motion Activated"
    _attr_icon = "mdi:motion-sensor"

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
        entry: ConfigEntry,
        device: Any,
    ) -> None:
        """Initialize the motion-activated switch entity."""
        super().__init__(coordinator, device)
        self._attr_unique_id = (
            f"{entry.data['petlibro_serial_number']}_motion_activated"
        )

    @property
    def is_on(self) -> bool:
        """Return true if fountain is in motion-activated (Smart) mode."""
        if not self.coordinator.data:
            return False
        return self.coordinator.data.get("is_motion_activated", False)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Enable motion-activated (Smart) mode."""
        _LOGGER.info("Enabling motion-activated pump mode")
        await self._device.set_motion_activated(True)
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Disable motion-activated mode (switch to continuous flow)."""
        _LOGGER.info("Disabling motion-activated pump mode (continuous)")
        await self._device.set_motion_activated(False)
        await self.coordinator.async_request_refresh()
