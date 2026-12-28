"""Switch platform for Petlibro integration."""

from __future__ import annotations

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from petlibro_local_ha.coordinator import PetlibroCoordinator
from petlibro_local_ha.devices.plwf116.switches import (
    PetlibroMotionActivatedSwitch,
    PetlibroPumpSwitch,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Petlibro switches."""
    runtime_data = entry.runtime_data
    coordinator: PetlibroCoordinator = runtime_data["coordinator"]
    device = runtime_data["device"]

    # Add switches for water fountain devices (PLWF116)
    if device.serial_number.upper().startswith("WF"):
        entities: list[SwitchEntity] = [
            PetlibroPumpSwitch(coordinator, entry, device),
            PetlibroMotionActivatedSwitch(coordinator, entry, device),
        ]
        async_add_entities(entities, update_before_add=True)
