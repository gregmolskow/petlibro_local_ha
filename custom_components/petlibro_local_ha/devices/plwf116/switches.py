from __future__ import annotations

from functools import cached_property
from typing import Any

from homeassistant.config_entries import ConfigEntry
from petlibro_local_ha.coordinator import PetlibroCoordinator
from petlibro_local_ha.devices.plbase.switch import PetlibroSwitchBase
from petlibro_local_ha.shared_const import LOGGER


class PetlibroPumpSwitch(PetlibroSwitchBase):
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

    @cached_property
    def icon(self) -> str:
        """Return icon based on power source."""
        return "mdi:pump" if self.is_on else "mdi:pump-off"

    @property
    def is_on(self) -> bool:  # pyright: ignore[reportIncompatibleVariableOverride]
        """Return true if the pump is on."""
        if not self.coordinator.data:
            return False
        return self.coordinator.data.get("is_pump_running", False)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on the pump."""
        LOGGER.info("Turning on pump")
        await self._device.start_pump()
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off the pump."""
        LOGGER.info("Turning off pump")
        await self._device.stop_pump()
        await self.coordinator.async_request_refresh()


class PetlibroMotionActivatedSwitch(PetlibroSwitchBase):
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

    @property
    def is_on(self) -> bool:  # pyright: ignore[reportIncompatibleVariableOverride]
        """Return true if fountain is in motion-activated (Smart) mode."""
        if not self.coordinator.data:
            return False
        return self.coordinator.data.get("is_motion_activated", False)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Enable motion-activated (Smart) mode."""
        LOGGER.info("Enabling motion-activated pump mode")
        await self._device.set_motion_activated(True)
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Disable motion-activated mode (switch to continuous flow)."""
        LOGGER.info("Disabling motion-activated pump mode (continuous)")
        await self._device.set_motion_activated(False)
        await self.coordinator.async_request_refresh()
