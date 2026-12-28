"""Cover platform for Petlibro integration."""

from homeassistant.components.cover import (
    CoverDeviceClass,
    CoverEntity,
    CoverEntityFeature,
)
from petlibro_local_ha.devices.plbase.coordinator_entity import (
    PetlibroCoordinatorEntityBase,
)


class PetlibroCoverEntity(PetlibroCoordinatorEntityBase, CoverEntity):  # pyright: ignore[reportIncompatibleVariableOverride]
    """Representation of a Petlibro feeder barn door as a cover entity."""

    _attr_device_class = CoverDeviceClass.SHUTTER
    _attr_supported_features = (
        CoverEntityFeature.OPEN | CoverEntityFeature.CLOSE
    )

    def _update_cover_state(self) -> None:
        data = self.coordinator.data or {}
        self._attr_is_opening = data.get("is_door_opening", False)
        self._attr_is_closing = data.get("is_door_closing", False)
        self._attr_is_closed = not data.get("is_door_open", False)
        self._attr_is_open = data.get("is_door_open", False)

    def _handle_coordinator_update(self) -> None:
        self._update_cover_state()
        super()._handle_coordinator_update()
