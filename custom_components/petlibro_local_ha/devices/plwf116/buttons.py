from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import cached_property

from ...coordinator import PetlibroCoordinator
from ...shared_const import LOGGER
from ..plbase.coordinator_entity import (
    PetlibroCoordinatorEntityBase,
)
from .ha_plwf116 import PLWF116


class PetlibroResetFilterButton(PetlibroCoordinatorEntityBase, ButtonEntity):  # pyright: ignore[reportIncompatibleVariableOverride]
    """Button to reset the water fountain filter status."""

    _attr_name = "Reset Filter"

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
        device: PLWF116,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the reset filter button entity."""
        super().__init__(coordinator)
        self._device = device
        self._attr_unique_id = (
            f"{entry.data['petlibro_serial_number']}_reset_filter"
        )

    async def async_press(self) -> None:
        """Handle the button press to reset filter status."""
        LOGGER.info("Resetting filter status via button press")
        await self._device.reset_filter()
        self.coordinator.async_set_updated_data(self._device.get_state_dict())

    @cached_property
    def icon(self) -> str:  # noqa: PLR6301
        """Return the icon for the reset filter button."""
        return "mdi:air-filter"
