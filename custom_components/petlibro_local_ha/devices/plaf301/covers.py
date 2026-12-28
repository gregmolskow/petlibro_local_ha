"""Cover platform for Petlibro integration."""

from typing import Any

from petlibro_local_ha.coordinator import PetlibroCoordinator
from petlibro_local_ha.devices.plaf301.ha_plaf301 import PLAF301
from petlibro_local_ha.devices.plbase.cover import PetlibroCoverEntity
from petlibro_local_ha.shared_const import LOGGER


class PLAF301CoverEntity(PetlibroCoverEntity):
    """Representation of a Petlibro feeder barn door as a cover entity."""

    _attr_has_entity_name = True
    _attr_name = "Food Cover"

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
        device: PLAF301,
    ) -> None:
        """Initialize the cover entity."""
        super().__init__(coordinator)
        self._device = device

    async def async_open_cover(self, **kwargs: Any) -> None:
        """Open the cover (barn door)."""
        LOGGER.info("Opening barn door")
        await self._device.open_door()
        # Request immediate refresh to show opening state
        await self.coordinator.async_request_refresh()

    async def async_close_cover(self, **kwargs: Any) -> None:
        """Close the cover (barn door)."""
        LOGGER.info("Closing barn door")
        await self._device.close_door()
        # Request immediate refresh to show closing state
        await self.coordinator.async_request_refresh()
