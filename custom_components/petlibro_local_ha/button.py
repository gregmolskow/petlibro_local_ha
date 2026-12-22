"""Button platform for Petlibro integration."""

from typing import Any

from homeassistant.components.button import ButtonEntity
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
    """Set up Petlibro button from a config entry."""
    runtime_data = entry.runtime_data
    coordinator: PetlibroCoordinator = runtime_data["coordinator"]
    device_type: str = runtime_data.get("device_type", "feeder")

    entities: list[ButtonEntity] = []
    if device_type == "feeder":
        entities.extend([
            PetlibroDispenseButton(coordinator, entry, portions=1),
            PetlibroResetFoodCheckButton(coordinator, entry),
        ])
    elif device_type == "fountain":
        entities.append(PetlibroResetFilterButton(coordinator, entry))

    if entities:
        async_add_entities(entities, update_before_add=True)


class _PetlibroButtonBase(CoordinatorEntity, ButtonEntity):
    """Shared base class for Petlibro button entities."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: PetlibroCoordinator) -> None:
        """Initialize the button entity."""
        super().__init__(coordinator)
        self._device = coordinator.device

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


class PetlibroDispenseButton(_PetlibroButtonBase):
    """Button to dispense food from the Petlibro feeder."""

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
        entry: ConfigEntry,
        portions: int = 1,
    ) -> None:
        """Initialize the dispense button entity."""
        super().__init__(coordinator)
        self._portions = portions
        self._feeder = coordinator.device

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
        _LOGGER.info(
            "Dispensing %s portion(s) via button press", self._portions
        )
        await self._feeder.dispense_food(self._portions)
        await self.coordinator.async_request_refresh()


class PetlibroResetFoodCheckButton(_PetlibroButtonBase):
    """Button to reset the feeder food check reminder timer."""

    _attr_name = "Reset Food Check"
    _attr_icon = "mdi:calendar-refresh"

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the reset food check button entity."""
        super().__init__(coordinator)
        self._entry = entry
        self._attr_unique_id = (
            f"{entry.data['petlibro_serial_number']}_reset_food_check"
        )

    @property
    def available(self) -> bool:
        """Allow resetting the local food check timer even if offline."""
        return self.coordinator.last_update_success

    async def async_press(self) -> None:
        """Handle the button press to reset the food check timer."""
        _LOGGER.info("Resetting food check timer via button press")
        new_ts = await self._device.reset_food_check()
        self.hass.config_entries.async_update_entry(
            self._entry,
            options={
                **self._entry.options,
                "food_check_last_reset": new_ts,
            },
        )
        await self.coordinator.async_request_refresh()


class PetlibroResetFilterButton(_PetlibroButtonBase):
    """Button to reset the water fountain filter status."""

    _attr_name = "Reset Filter"

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the reset filter button entity."""
        super().__init__(coordinator)
        self._attr_unique_id = (
            f"{entry.data['petlibro_serial_number']}_reset_filter"
        )

    async def async_press(self) -> None:
        """Handle the button press to reset filter status."""
        _LOGGER.info("Resetting filter status via button press")
        await self._device.reset_filter()
        await self.coordinator.async_request_refresh()

    @property
    def icon(self) -> str:
        """Return the icon for the reset filter button."""
        return "mdi:air-filter"
