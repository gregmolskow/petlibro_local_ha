from functools import cached_property

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from ...coordinator import PetlibroCoordinator
from ...shared_const import DOMAIN


class PetlibroCoordinatorEntityBase(CoordinatorEntity):
    """Shared base class for Petlibro sensor entities."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
    ) -> None:
        """Initialize the sensor entity."""
        super().__init__(coordinator)
        self._device_init = coordinator.device

    @cached_property
    def device_info(self) -> DeviceInfo:
        """Return device information."""
        return DeviceInfo(
            identifiers={(DOMAIN, self._device_init.serial_number)},
            name=self._device_init.name,
            manufacturer=self._device_init.manufacturer,
            model=self._device_init.model,
            sw_version=(
                self._device_init._startup_info.softwareVersion
                if self._device_init._startup_info.softwareVersion
                else None
            ),
        )

    async def async_added_to_hass(self) -> None:
        """Populate initial state from coordinator data when added to hass."""
        await super().async_added_to_hass()
        self._handle_coordinator_update()

    def _update_base_states(self) -> None:
        """Update the base states of the entity."""
        data = self.coordinator.data or {}
        self._attr_available = data.get("is_online", False)

    def _handle_coordinator_update(self) -> None:
        self._update_base_states()
        super()._handle_coordinator_update()
