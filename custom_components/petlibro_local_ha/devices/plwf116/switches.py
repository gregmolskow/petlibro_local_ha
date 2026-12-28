from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry

from ...coordinator import PetlibroCoordinator
from ...shared_const import LOGGER
from ..plbase.coordinator_entity import (
    PetlibroCoordinatorEntityBase,
)


class PetlibroPumpSwitch(PetlibroCoordinatorEntityBase, SwitchEntity):  # pyright: ignore[reportIncompatibleVariableOverride]
    """Switch to control the water fountain pump."""

    _attr_name = "Pump"

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
        entry: ConfigEntry,
        device: Any,
    ) -> None:
        """Initialize the pump switch entity."""
        super().__init__(coordinator)
        self._device = device
        self._attr_unique_id = f"{entry.data['petlibro_serial_number']}_pump"

    @property
    def _icon(self) -> str:
        """Return icon based on power source."""
        return "mdi:pump" if self._is_on else "mdi:pump-off"

    def _handle_coordinator_update(self) -> None:
        self._attr_is_on = self._is_on
        self._attr_icon = self._icon
        super()._handle_coordinator_update()

    @property
    def _is_on(self) -> bool:
        """Return true if the pump is on."""
        if not self.coordinator.data:
            return False
        return self.coordinator.data.get("is_pump_running", False)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on the pump."""
        LOGGER.info("Turning on pump")
        await self._device.start_pump()
        self.coordinator.async_set_updated_data(self._device.get_state_dict())

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off the pump."""
        LOGGER.info("Turning off pump")
        await self._device.stop_pump()
        self.coordinator.async_set_updated_data(self._device.get_state_dict())


class PetlibroMotionActivatedSwitch(  # pyright: ignore[reportIncompatibleVariableOverride]
    PetlibroCoordinatorEntityBase,
    SwitchEntity,
):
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
        super().__init__(coordinator)
        self._device = device
        self._attr_unique_id = (
            f"{entry.data['petlibro_serial_number']}_motion_activated"
        )

    def _handle_coordinator_update(self) -> None:
        self._attr_is_on = self._is_on
        super()._handle_coordinator_update()

    @property
    def _is_on(self) -> bool:
        """Return true if fountain is in motion-activated (Smart) mode."""
        if not self.coordinator.data:
            return False
        return self.coordinator.data.get("is_motion_activated", False)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Enable motion-activated (Smart) mode."""
        LOGGER.info("Enabling motion-activated pump mode")
        await self._device.set_motion_activated(True)
        self.coordinator.async_set_updated_data(self._device.get_state_dict())

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Disable motion-activated mode (switch to continuous flow)."""
        LOGGER.info("Disabling motion-activated pump mode (continuous)")
        await self._device.set_motion_activated(False)
        self.coordinator.async_set_updated_data(self._device.get_state_dict())
