"""Button platform for Petlibro integration."""

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from petlibro_local_ha.coordinator import PetlibroCoordinator
from petlibro_local_ha.devices.plaf301.buttons import (
    PetlibroDispenseButton,
    PetlibroResetFoodCheckButton,
)
from petlibro_local_ha.devices.plwf116.buttons import (
    PetlibroResetFilterButton,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Petlibro button from a config entry."""
    runtime_data = entry.runtime_data
    coordinator: PetlibroCoordinator = runtime_data["coordinator"]
    device_type: str = runtime_data.get("device_type", "feeder")
    device = runtime_data["device"]

    entities: list[ButtonEntity] = []
    if device_type == "feeder":
        entities.extend([
            PetlibroDispenseButton(coordinator, device, entry, portions=1),
            PetlibroResetFoodCheckButton(coordinator, device, entry),
        ])
    elif device_type == "fountain":
        entities.append(PetlibroResetFilterButton(coordinator, device, entry))

    if entities:
        async_add_entities(entities, update_before_add=True)
