"""Constants for the Petlibro MQTT Home Assistant integration."""

from __future__ import annotations

# Error codes
ERROR_LOW_WATER = "low water"
ERROR_LOW_WATER_WARNING = "low water warning"
ERROR_FILTER_REPLACE = "replace filter"
ERROR_UNKNOWN = "unknown"
ERROR_NONE = "none"

# Pump switch values (inverted on the wire)
PUMP_ON = 0
PUMP_OFF = 1

# Water flow modes (useWaterType on PLWF116)
WATER_TYPE_SMART = 2
WATER_TYPE_INTERMITTENT = 1
WATER_TYPE_CONTINUOUS = 0

# Low water threshold percentages
LOW_WATER_THRESHOLD_PERCENT = 20
LOW_WATER_WARNING_THRESHOLD_PERCENT = 50

# Low water threashold values
LOW_WATER_THRESHOLD = 1500
LOW_WATER_WARNING_THRESHOLD = 2300
FULL_LEVEL = 3665

# Power type values
POWER_TYPE_BATTERY = 2

# Filter replacement defaults
DEFAULT_FILTER_DAYS = 30
SECONDS_PER_DAY = 86_400
