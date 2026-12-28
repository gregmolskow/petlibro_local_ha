"""PLWF116 Petlibro water fountain device handler."""

from __future__ import annotations

import json
import time
from typing import TYPE_CHECKING, Any

import numpy as np
from homeassistant.core import callback

from ...shared_const import (
    LOGGER,
    MODEL_PLWF116,
)
from ..plbase.ha_petlibro_base import PetlibroDeviceBase
from .plwf116_const import (
    DEFAULT_EMPTY_WATER_THRESHOLD_PERCENT,
    DEFAULT_FILTER_DAYS,
    DEFAULT_LOW_WATER_THRESHOLD_PERCENT,
    EMPTY_LEVEL,
    NET_LEVEL,
    POWER_TYPE_BATTERY,
    PUMP_OFF,
    PUMP_ON,
    SECONDS_PER_DAY,
    WATER_TYPE_CONTINUOUS,
    WATER_TYPE_SMART,
    PLF116ErrorCode,
    PLWF116State,
)
from .plwf116_message_data import (
    ATTR_PUSH_EVENT,
    ATTR_SET_SERVICE,
    WATER_CAP_EVENT,
)

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from paho.mqtt.client import MQTTMessage


class PLWF116(PetlibroDeviceBase):
    """MQTT-enabled Petlibro PLWF116 water fountain."""

    def __init__(
        self,
        hass: HomeAssistant,
        serial_number: str,
        name: str,
        empty_threshold: int = DEFAULT_EMPTY_WATER_THRESHOLD_PERCENT,
        low_threshold: int = DEFAULT_LOW_WATER_THRESHOLD_PERCENT,
    ) -> None:
        """Initialize the water fountain.

        Args:
            hass: Home Assistant instance
            serial_number: Device serial number
            name: Friendly name for the device
        """
        super().__init__(hass, serial_number, name, MODEL_PLWF116)

        # Import device-specific message types
        self._attr_state: ATTR_PUSH_EVENT = ATTR_PUSH_EVENT()
        self._water_cap_state: WATER_CAP_EVENT = WATER_CAP_EVENT()

        # Derived state
        self._pump_running = False
        self._light_on = False
        self._needs_filter_replacement = False
        self._empty_threshold: int = empty_threshold
        self._low_threshold: int = low_threshold

    # ==================== Lifecycle Methods ====================

    async def _device_specific_start(self) -> None:  # noqa: PLR6301
        """Perform water fountain-specific initialization."""
        LOGGER.debug("Water fountain initialization complete")
        # Device will send ATTR_PUSH_EVENT and WATER_CAP_EVENT automatically

    async def _device_specific_cleanup(self) -> None:
        """Perform water fountain-specific cleanup."""
        # No specific cleanup needed for water fountain

    # ==================== Water Fountain Properties ====================

    @property
    def water_weight_percent(self) -> int:
        """Get water level as percentage (0-100)."""
        return int(np.ceil(np.min((self.water_weight / NET_LEVEL, 1.0)) * 100))

    @property
    def water_weight(self) -> int:
        """Get absolute water weight."""
        return self._water_cap_state.weight - EMPTY_LEVEL

    @property
    def cat_detected(self) -> bool:
        """Check if water is detected by radar sensor."""
        return self._water_cap_state.radarDetected

    @property
    def is_empty(self) -> bool:
        """Check if water level is low."""
        return self.water_weight_percent <= self._empty_threshold

    @property
    def is_low(self) -> bool:
        """Check if water level is empty."""
        return self.water_weight_percent <= self._low_threshold

    @property
    def is_pump_running(self) -> bool:
        """Check if the water pump is running (waterStopSwitch=0 means ON)."""
        return self._attr_state.waterStopSwitch == PUMP_ON

    @property
    def use_water_type(self) -> int | None:
        """Get current water flow mode (0=Continuous, 1=Intermittent, 2=Smart)."""
        return self._attr_state.useWaterType

    @property
    def is_motion_activated(self) -> bool:
        """Check if the fountain is in Smart (motion-activated) mode."""
        return self._attr_state.useWaterType == WATER_TYPE_SMART

    @property
    def filter_next_replacement_timestamp(self) -> int | None:
        """Get timestamp when filter should be replaced."""
        return self._attr_state.filterNextReplacementTimestamp

    @property
    def needs_filter_replacement(self) -> bool:
        """Check if filter needs replacement."""
        return self._attr_state.filterLedSwitch == 1

    @property
    def is_light_enabled(self) -> bool:
        """Check if light is enabled."""
        return self._attr_state.enableLight

    @property
    def is_light_on(self) -> bool:
        """Check if light is currently on."""
        return self._attr_state.lightSwitch

    @property
    def battery_level(self) -> int | None:
        """Get battery level percentage."""
        return self._attr_state.electricQuantity

    @property
    def battery_state(self) -> str:
        """Get battery state description."""
        return self._attr_state.batteryState

    @property
    def is_on_battery(self) -> bool:
        """Check if the fountain is currently running on battery power."""
        bstate = (self._attr_state.batteryState or "").upper()
        if bstate:
            return bstate not in {"CHARGING", "CHARGED"}
        return self._attr_state.powerType == POWER_TYPE_BATTERY

    @property
    def current_state(self) -> str:
        """Get the current state of the device."""
        if self.is_empty:
            return PLWF116State.ERROR
        if self.is_low or self.needs_filter_replacement:
            return PLWF116State.WARNING
        if self.is_online:
            return PLWF116State.IDLE
        return PLWF116State.UNKNOWN

    @property
    def error_code(self) -> str:
        """Get current error code."""
        if self.is_empty:
            return PLF116ErrorCode.EMPTY
        if self.is_low:
            return PLF116ErrorCode.LOW
        if self.needs_filter_replacement:
            return PLF116ErrorCode.FILTER_REPLACE
        return PLF116ErrorCode.NONE

    # ==================== State Management ====================

    def get_state_dict(self) -> dict[str, Any]:
        """Get state as dictionary for coordinator.

        Returns:
            dict: Current device state
        """
        return {
            "state": self.current_state,
            "water_weight_percent": self.water_weight_percent,
            "water_weight": self.water_weight,
            "is_water_detected": self.cat_detected,
            "is_empty": self.is_empty,
            "is_low": self.is_low,
            "needs_filter_replacement": self.needs_filter_replacement,
            "filter_next_replacement_timestamp": self.filter_next_replacement_timestamp,
            "is_light_enabled": self.is_light_enabled,
            "is_light_on": self.is_light_on,
            "is_pump_running": self.is_pump_running,
            "use_water_type": self.use_water_type,
            "is_motion_activated": self.is_motion_activated,
            "battery_level": self.battery_level,
            "battery_state": self.battery_state,
            "is_on_battery": self.is_on_battery,
            "error_code": self.error_code,
            "rssi": self._heartbeat.rssi,
            "is_online": self.is_online,
            "last_seen": self.last_seen,
            "seconds_since_heartbeat": self.seconds_since_last_heartbeat,
        }

    # ==================== MQTT Message Handlers ====================

    @callback
    def _handle_event_message(self, msg: MQTTMessage) -> None:
        """Handle incoming event messages for water fountain.

        Args:
            msg: MQTT message received
        """
        try:
            LOGGER.debug(f"{msg=}")
            payload: dict = json.loads(msg.payload)
            cmd = payload.get("cmd")
            update: bool = True

            if cmd == "ATTR_PUSH_EVENT":
                self._attr_state.from_mqtt_payload(payload)
                LOGGER.debug(
                    "Updated fountain attributes: light=%s, lowWater=%s, battery=%s%%, waterStopSwitch=%s, useWaterType=%s",
                    self._attr_state.lightSwitch,
                    self._attr_state.lowWater,
                    self._attr_state.electricQuantity,
                    self._attr_state.waterStopSwitch,
                    self._attr_state.useWaterType,
                )

            elif cmd == "WATER_CAP_EVENT":
                self._water_cap_state.from_mqtt_payload(payload)
                LOGGER.debug(
                    "Updated water capacity: weight=%s%% (%sg), radarDetected=%s, batch=%s/%s",
                    self._water_cap_state.weightPercent,
                    self._water_cap_state.weight,
                    self._water_cap_state.radarDetected,
                    self._water_cap_state.batchIndex,
                    self._water_cap_state.totalBatches,
                )

            elif cmd == "DEVICE_START_EVENT":
                self._startup_info.from_mqtt_payload(payload)
                LOGGER.info(
                    "Fountain started: %s", self._startup_info.softwareVersion
                )

            else:
                LOGGER.warning("Unknown fountain event command: %s", cmd)
                update = False

            # Notify callback of state change
            if self._state_change_callback and update:
                LOGGER.debug("Updating values from fountain state change")
                self.hass.async_create_task(self._state_change_callback())

        except Exception as err:
            LOGGER.exception("Error handling fountain event message: %s", err)

    def _handle_device_specific_control_response(
        self, cmd: str, payload: dict
    ) -> bool:
        """Handle water fountain-specific control responses.

        Args:
            cmd: Command name from the response
            payload: Full response payload

        Returns:
            bool: True if response was handled
        """
        if cmd in {"ATTR_SET_SERVICE", "ATTR_GET_SERVICE"}:
            code = payload.get("code", 0)
            if code == 0:
                self._attr_state.from_mqtt_payload(payload)
                LOGGER.debug("Fountain %s ack: %s", cmd, payload)
                if self._state_change_callback:
                    self.hass.async_create_task(self._state_change_callback())
            else:
                LOGGER.warning("Fountain %s error code: %s", cmd, code)
            return True

        LOGGER.debug("Fountain control response: %s - %s", cmd, payload)
        return False

    # ==================== Water Fountain Commands ====================

    async def _send_attr_set(self, **kwargs: Any) -> None:
        """Publish an ATTR_SET_SERVICE command to the water fountain."""
        msg = ATTR_SET_SERVICE(**kwargs)
        msg.ts = int(time.time() * 1000)
        msg.msgId = f"{self._sn}_{int(time.time())}"
        await self._publish_command(msg)

    async def start_pump(self) -> None:
        """Turn on the water fountain pump."""
        LOGGER.info("Starting water fountain pump on %s", self._sn)
        self._attr_state.waterStopSwitch = PUMP_ON
        await self._send_attr_set(waterStopSwitch=PUMP_ON)
        await self._notify_state_change()

    async def stop_pump(self) -> None:
        """Turn off the water fountain pump."""
        LOGGER.info("Stopping water fountain pump on %s", self._sn)
        self._attr_state.waterStopSwitch = PUMP_OFF
        await self._send_attr_set(waterStopSwitch=PUMP_OFF)
        await self._notify_state_change()

    async def set_motion_activated(self, enabled: bool) -> None:
        """Enable or disable motion-activated (Smart) pump mode.

        Args:
            enabled: True for Smart (motion-activated), False for Continuous flow.
        """
        water_type = WATER_TYPE_SMART if enabled else WATER_TYPE_CONTINUOUS
        LOGGER.info(
            "Setting water fountain %s mode to %s (useWaterType=%d)",
            self._sn,
            "Smart (motion-activated)" if enabled else "Continuous",
            water_type,
        )
        self._attr_state.useWaterType = water_type
        await self._send_attr_set(useWaterType=water_type)
        await self._notify_state_change()

    async def reset_filter(self, days: int = DEFAULT_FILTER_DAYS) -> None:
        """Reset the filter replacement timer and clear the filter alert.

        Args:
            days: Number of days until the next filter replacement.
        """
        next_ts = int((time.time() + days * SECONDS_PER_DAY) * 1000)
        LOGGER.info(
            "Resetting filter status on %s (next replacement in %d days)",
            self._sn,
            days,
        )
        self._attr_state.filterNextReplacementTimestamp = next_ts
        self._attr_state.filterLedSwitch = 0
        await self._send_attr_set(
            filterNextReplacementTimestamp=next_ts,
            filterLedSwitch=0,
        )
        await self._notify_state_change()
