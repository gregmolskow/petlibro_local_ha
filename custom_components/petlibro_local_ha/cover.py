"""Cover platform for Petlibro integration."""

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from petlibro_local_ha.devices.plaf301.covers import PLAF301CoverEntity

from .coordinator import PetlibroCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Petlibro cover from a config entry."""
    coordinator: PetlibroCoordinator = entry.runtime_data["coordinator"]
    runtime_data = entry.runtime_data
    device = runtime_data["device"]

    async_add_entities(
        [PLAF301CoverEntity(coordinator, device)],
        update_before_add=True,
    )
