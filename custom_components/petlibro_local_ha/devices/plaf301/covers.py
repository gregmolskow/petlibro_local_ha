"""Cover platform for Petlibro integration."""

from typing import Any

from ...coordinator import PetlibroCoordinator
from ...shared_const import LOGGER
from ..plbase.cover import PetlibroCoverEntity
from .ha_plaf301 import PLAF301


class PLAF301CoverEntity(PetlibroCoverEntity):
    """Representation of a Petlibro feeder barn door as a cover entity."""

    _attr_has_entity_name = True
    _attr_name = "Food Cover"

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
        device: PLAF301,
        entry: Any,
    ) -> None:
        """Initialize the cover entity."""
        super().__init__(coordinator)
        self._device = device
        self._attr_unique_id = (
            f"{entry.data['petlibro_serial_number']}_cover"
        )

    async def async_open_cover(self, **kwargs: Any) -> None:
        """Open the cover (barn door)."""
        LOGGER.info("Opening barn door")
        await self._device.open_door()
        # Request immediate refresh to show opening state
        self.coordinator.async_set_updated_data(self._device.get_state_dict())

    async def async_close_cover(self, **kwargs: Any) -> None:
        """Close the cover (barn door)."""
        LOGGER.info("Closing barn door")
        await self._device.close_door()
        # Request immediate refresh to show closing state
        self.coordinator.async_set_updated_data(self._device.get_state_dict())
