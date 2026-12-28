"""Constants for the Petlibro MQTT Home Assistant integration."""

from __future__ import annotations


class PLWF116State:
    """Enum for the different states of the PLWF116 water fountain."""

    UNKNOWN = "Unknown"
    """Unknown state"""
    IDLE = "Idle"
    """Idle state"""
    WARNING = "Warning"
    """Warning state"""
    ERROR = "Error"
    """The device is in an error state"""
    OFFLINE = "Offline"
    """The device is offline"""


class PLF116ErrorCode:
    """Enum for the different error codes of the PLWF116 water fountain."""

    EMPTY = "Empty"
    """The device is empty"""
    LOW = "Low"
    """The device is low"""
    FILTER_REPLACE = "Replace Filter"
    """The filter needs to be replaced"""
    UNKNOWN = "Unknown"
    """Unknown error"""
    NONE = "None"
    """No error"""
    OFFLINE = "Offline"


# Pump switch values (inverted on the wire)
PUMP_ON = 0
PUMP_OFF = 1

# Water flow modes (useWaterType on PLWF116)
WATER_TYPE_SMART = 2
WATER_TYPE_INTERMITTENT = 1
WATER_TYPE_CONTINUOUS = 0

# Low water threshold percentages
DEFAULT_EMPTY_WATER_THRESHOLD_PERCENT = 20
DEFAULT_LOW_WATER_THRESHOLD_PERCENT = 50

# Water level values
EMPTY_LEVEL = 1500
FULL_LEVEL = 3665
NET_LEVEL = FULL_LEVEL - EMPTY_LEVEL

# Power type values
POWER_TYPE_BATTERY = 2

# Filter replacement defaults
DEFAULT_FILTER_DAYS = 30
SECONDS_PER_DAY = 86_400
