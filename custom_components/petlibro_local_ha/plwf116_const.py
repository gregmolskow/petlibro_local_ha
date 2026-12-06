"""Constants for the Petlibro MQTT Home Assistant integration."""

from __future__ import annotations

# Error codes
ERROR_LOW_WATER = "low water"
ERROR_FILTER_REPLACE = "replace filter"
ERROR_UNKNOWN = "unknown"
ERROR_NONE = "none"

# Pump switch values (inverted on the wire)
PUMP_ON = 0
PUMP_OFF = 1

# Water flow modes (useWaterType on PLWF116)
WATER_TYPE_SMART = 0
WATER_TYPE_INTERMITTENT = 1
WATER_TYPE_CONTINUOUS = 2

# Low water threshold percentage
LOW_WATER_THRESHOLD_PERCENT = 20

# Power type values
POWER_TYPE_BATTERY = 2

# Filter replacement defaults
DEFAULT_FILTER_DAYS = 30
SECONDS_PER_DAY = 86_400
