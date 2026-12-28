from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry

from ...coordinator import PetlibroCoordinator
from ...shared_const import LOGGER
from ..plbase.coordinator_entity import (
    PetlibroCoordinatorEntityBase,
)
from .ha_plaf301 import PLAF301


class PetlibroDispenseButton(PetlibroCoordinatorEntityBase, ButtonEntity):  # pyright: ignore[reportIncompatibleVariableOverride]
    """Button to dispense food from the Petlibro feeder."""

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
        device: PLAF301,
        entry: ConfigEntry,
        portions: int = 1,
    ) -> None:
        """Initialize the dispense button entity."""
        super().__init__(coordinator)
        self._device = device
        self._portions = portions

        # Set unique ID and name based on portions
        self._attr_unique_id = (
            f"{entry.data['petlibro_serial_number']}_dispense_{portions}"
        )

        if portions == 1:
            self._attr_name = "Dispense Food"
            self._attr_icon = "mdi:bowl"
        else:
            self._attr_name = f"Dispense {portions} Portions"
            self._attr_icon = "mdi:bowl-outline"

    async def async_press(self) -> None:
        """Handle the button press."""
        LOGGER.info("Dispensing %s portion(s) via button press", self._portions)
        await self._device.dispense_food(self._portions)
        self.coordinator.async_set_updated_data(self._device.get_state_dict())


class PetlibroResetFoodCheckButton(PetlibroCoordinatorEntityBase, ButtonEntity):  # pyright: ignore[reportIncompatibleVariableOverride]
    """Button to reset the feeder food check reminder timer."""

    _attr_name = "Reset Food Check"
    _attr_icon = "mdi:calendar-refresh"

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
        device: PLAF301,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the reset food check button entity."""
        super().__init__(coordinator)
        self._device = device
        self._entry = entry
        self._attr_unique_id = (
            f"{entry.data['petlibro_serial_number']}_reset_food_check"
        )

    async def async_press(self) -> None:
        """Handle the button press to reset the food check timer."""
        LOGGER.info("Resetting food check timer via button press")
        new_ts = await self._device.reset_food_check()
        self.hass.config_entries.async_update_entry(
            self._entry,
            options={
                **self._entry.options,
                "food_check_last_reset": new_ts,
            },
        )
        self.coordinator.async_set_updated_data(self._device.get_state_dict())
