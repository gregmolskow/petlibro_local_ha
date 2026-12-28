"""Sensor platform for Petlibro integration."""

from homeassistant.components.sensor import (
    SensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from petlibro_local_ha.devices.plaf301.sensors import (
    PLAF301FoodCheckSensor,
    PLAF301NextMealSensor,
    PLAF301StatusSensor,
)
from petlibro_local_ha.devices.plbase.battery import BatterySensor
from petlibro_local_ha.devices.plbase.hearbeat import PetlibroConnectivitySensor
from petlibro_local_ha.devices.plbase.power_source import PowerSourceSensor
from petlibro_local_ha.devices.plbase.rssi import PetlibroRSSISensor
from petlibro_local_ha.devices.plwf116.sensors import (
    PLWF116FilterReplacementSensor,
    PLWF116StatusSensor,
    PLWF116WaterLevelSensor,
)

from .coordinator import PetlibroCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Petlibro sensors from a config entry."""
    runtime_data = entry.runtime_data
    coordinator: PetlibroCoordinator = runtime_data["coordinator"]
    device_type: str = runtime_data.get("device_type", "feeder")
    device = runtime_data["device"]

    entities: list[SensorEntity] = []

    if device_type == "feeder":
        entities.extend([
            PLAF301StatusSensor(coordinator, entry),
            PLAF301NextMealSensor(coordinator, entry),
            PLAF301FoodCheckSensor(coordinator, entry),
            PetlibroRSSISensor(coordinator, entry),
            BatterySensor(coordinator, entry),
            PowerSourceSensor(coordinator, entry),
            PetlibroConnectivitySensor(coordinator, entry),
        ])
    if device_type == "fountain":
        entities.extend([
            PLWF116StatusSensor(coordinator, entry),
            PLWF116WaterLevelSensor(coordinator, device, entry),
            BatterySensor(coordinator, entry),
            PowerSourceSensor(coordinator, entry),
            PetlibroRSSISensor(coordinator, entry),
            PLWF116FilterReplacementSensor(coordinator, entry),
            PetlibroConnectivitySensor(coordinator, entry),
        ])

    async_add_entities(entities, update_before_add=True)
