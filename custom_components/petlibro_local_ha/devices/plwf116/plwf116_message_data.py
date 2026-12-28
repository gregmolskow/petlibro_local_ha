from dataclasses import dataclass

from ...message_data import PetlibroMessage


@dataclass
class WATER_CAP_EVENT(PetlibroMessage):
    """Water capacity event from device."""

    batchIndex: int = 1
    totalBatches: int = 1
    content: list[dict] | None = None

    @property
    def weightPercent(self) -> int:
        """Get water level as percentage (0-100)."""
        if self.content is None:
            return -2

        recent = self.content[-1]
        return recent.get("weightPercent", -1)

    @property
    def weight(self) -> int:
        """Get water level in grams."""
        if self.content is None:
            return -2

        recent = self.content[-1]
        return recent.get("weight", -1)

    @property
    def radarDetected(self) -> bool:
        """Get radar detection status."""
        if self.content is None:
            return False

        recent = self.content[-1]
        return recent.get("radarDetected", False)


@dataclass
class ATTR_PUSH_EVENT(PetlibroMessage):
    """Attribute push event from device."""

    powerType: int | None = None
    electricQuantity: int | None = None
    batteryState: str = ""
    useWaterType: int | None = None
    lowWater: int | None = None
    wifiSsid: str | None = None
    enableLight: bool = False
    lightSwitch: bool = False
    lightAgingType: int | None = None
    filterNextReplacementTimestamp: int | None = None
    filterLedSwitch: int | None = None
    radarGain: int | None = None
    radarSensingThreshold: int | None = None
    waterStopSwitch: int | None = None
    sensingWaterDuration: int | None = None


@dataclass
class ATTR_SET_SERVICE(PetlibroMessage):
    """Service to set water fountain attributes."""

    waterStopSwitch: int | None = None
    useWaterType: int | None = None
    useWaterDuration: int | None = None
    useWaterInterval: int | None = None
    enableLight: bool | None = None
    lightSwitch: bool | None = None
    filterNextReplacementTimestamp: int | None = None
    filterLedSwitch: int | None = None
