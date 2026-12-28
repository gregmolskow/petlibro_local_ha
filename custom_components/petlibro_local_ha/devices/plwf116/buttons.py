from homeassistant.config_entries import ConfigEntry
from homeassistant.core import cached_property
from petlibro_local_ha.coordinator import PetlibroCoordinator
from petlibro_local_ha.devices.plbase.button import PetlibroButtonBase
from petlibro_local_ha.devices.plwf116.ha_plwf116 import PLWF116
from petlibro_local_ha.shared_const import LOGGER


class PetlibroResetFilterButton(PetlibroButtonBase):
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
        await self.coordinator.async_request_refresh()

    @cached_property
    def icon(self) -> str:  # noqa: PLR6301
        """Return the icon for the reset filter button."""
        return "mdi:air-filter"
