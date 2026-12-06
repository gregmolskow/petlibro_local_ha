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

# Water flow modes (useWaterType)
WATER_TYPE_CONTINUOUS = 0
WATER_TYPE_INTERMITTENT = 1
WATER_TYPE_SMART = 2

# Low water threshold percentage
LOW_WATER_THRESHOLD_PERCENT = 20
