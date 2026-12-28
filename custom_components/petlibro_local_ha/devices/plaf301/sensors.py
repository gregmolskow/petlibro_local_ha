"""Sensor platform for Petlibro integration."""

from datetime import UTC, datetime, timedelta
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from petlibro_local_ha.coordinator import PetlibroCoordinator
from petlibro_local_ha.devices.plaf301.schedule_helpers import (
    format_repeat_days,
)
from petlibro_local_ha.devices.plbase.coordinator_entity import (
    PetlibroCoordinatorEntityBase,
)
from petlibro_local_ha.shared_const import utc_to_local_time


class PLAF301StatusSensor(PetlibroCoordinatorEntityBase, SensorEntity):  # pyright: ignore[reportIncompatibleVariableOverride]
    """Sensor showing current device status/state."""

    _attr_has_entity_name = True
    _attr_icon = "mdi:information-outline"

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.data['petlibro_serial_number']}_status"
        self._attr_name = f"{entry.data['petlibro_device_name']} Status"

    @property
    def _current_state(self) -> str:  # noqa: PLR0911
        """Return the state of the sensor."""
        if not self.coordinator.data:
            return "Unknown"

        # Check various states in priority order
        if not self.coordinator.data.get("is_online", False):
            return "Offline"
        if self.coordinator.data.get("is_dispensing", False):
            return "Dispensing"
        if self.coordinator.data.get("is_door_opening", False):
            return "Door Opening"
        if self.coordinator.data.get("is_door_closing", False):
            return "Door Closing"
        if self.coordinator.data.get("is_empty", False):
            return "Empty"
        if self.coordinator.data.get("is_clogged", False):
            return "Clogged"
        if self.coordinator.data.get("needs_food_check", False):
            return "Check Food"
        if self.coordinator.data.get("is_door_open", False):
            return "Door Open"
        return "Idle"

    def _handle_coordinator_update(self) -> None:
        super()._handle_coordinator_update()
        self._attr_native_value = self._current_state
        self._attr_icon = self._icon
        self._attr_extra_state_attributes = self._extra_state_attributes

    @property
    def _icon(self) -> str:
        """Return icon based on state."""
        if not self.coordinator.data:
            return "mdi:help-circle-outline"

        status: str = self._current_state
        icon_map = {
            "Offline": "mdi:cloud-off-outline",
            "Dispensing": "mdi:food-drumstick",
            "Door Opening": "mdi:door-open",
            "Door Closing": "mdi:door-closed",
            "Empty": "mdi:alert-circle-outline",
            "Clogged": "mdi:alert-outline",
            "Check Food": "mdi:calendar-alert",
            "Door Open": "mdi:door-open",
            "Idle": "mdi:check-circle-outline",
        }
        return icon_map.get(status, "mdi:information-outline")

    @property
    def _extra_state_attributes(self) -> dict[str, Any]:
        """Return additional state attributes."""
        if not self.coordinator.data:
            return {}

        return {
            "error_code": self.coordinator.data.get("error_code", "none"),
            "state_code": self.coordinator.data.get("state"),
            "online": self.coordinator.data.get("is_online", False),
            "door_open": self.coordinator.data.get("is_door_open", False),
            "dispensing": self.coordinator.data.get("is_dispensing", False),
            "empty": self.coordinator.data.get("is_empty", False),
            "clogged": self.coordinator.data.get("is_clogged", False),
            "needs_food_check": self.coordinator.data.get(
                "needs_food_check", False
            ),
        }


class PLAF301NextMealSensor(PetlibroCoordinatorEntityBase, SensorEntity):  # pyright: ignore[reportIncompatibleVariableOverride]
    """Sensor displaying the next scheduled meal timestamp and active schedules."""

    _attr_has_entity_name = True
    _attr_name = "Next Scheduled Meal"
    _attr_translation_key = "next_meal"
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_icon = "mdi:clock-outline"

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._attr_unique_id = (
            f"{entry.data['petlibro_serial_number']}_next_meal"
        )
        self._device = coordinator.device

    def _get_next_meal(self) -> tuple[datetime | None, dict[str, Any] | None]:
        """Calculate the next meal datetime and plan."""
        plans = (self.coordinator.data or {}).get("feeding_plans", [])
        if not plans:
            return None, None

        now = datetime.now(UTC)
        candidates: list[tuple[datetime, dict[str, Any]]] = []

        for plan in plans:
            if isinstance(plan, dict):
                exec_time = plan.get("executionTime")
                repeat_day = plan.get("repeatDay") or [1, 2, 3, 4, 5, 6, 7]
            else:
                exec_time = getattr(plan, "executionTime", "")
                repeat_day = getattr(plan, "repeatDay", None) or [
                    1,
                    2,
                    3,
                    4,
                    5,
                    6,
                    7,
                ]

            if not exec_time or ":" not in str(exec_time):
                continue

            try:
                parts = str(exec_time).split(":")
                h, m = int(parts[0]), int(parts[1])
            except (ValueError, IndexError):
                continue

            for day_offset in range(8):
                candidate_date = now.date() + timedelta(days=day_offset)
                pl_day = candidate_date.weekday() + 1
                if pl_day not in repeat_day:
                    continue

                candidate = datetime(
                    candidate_date.year,
                    candidate_date.month,
                    candidate_date.day,
                    h,
                    m,
                    tzinfo=UTC,
                )
                if candidate > now:
                    p_dict = plan if isinstance(plan, dict) else plan.to_dict()
                    candidates.append((candidate, p_dict))
                    break

        if not candidates:
            return None, None

        return min(candidates, key=lambda x: x[0])

    def _handle_coordinator_update(self) -> None:
        super()._handle_coordinator_update()
        next_dt, attrs = self._get_extra_state_attributes
        self._attr_native_value = next_dt
        self._attr_extra_state_attributes = attrs

    @property
    def _get_extra_state_attributes(  # noqa: PLR0914
        self,
    ) -> tuple[datetime | None, dict[str, Any]]:
        """Return additional attributes about schedules and next meal."""
        next_dt, next_plan = self._get_next_meal()
        plans = (self.coordinator.data or {}).get("feeding_plans", [])

        formatted_schedules: list[dict[str, Any]] = []
        summary_lines: list[str] = []
        total_daily_portions = 0

        for idx, plan in enumerate(plans):
            p_dict = plan if isinstance(plan, dict) else plan.to_dict()
            utc_time = p_dict.get("executionTime", "")
            portions = p_dict.get("grainNum", 1)
            raw_days = p_dict.get("repeatDay") or [1, 2, 3, 4, 5, 6, 7]
            plan_id = p_dict.get("planId", idx + 1)

            if utc_time and ":" in utc_time:
                try:
                    local_time, local_days = utc_to_local_time(
                        utc_time, raw_days
                    )
                except Exception:
                    local_time = utc_time
                    local_days = raw_days
            else:
                local_time = utc_time
                local_days = raw_days

            days_str = format_repeat_days(local_days)
            portion_str = (
                f"{portions} portion"
                if portions == 1
                else f"{portions} portions"
            )

            formatted_schedules.append({
                "plan_id": plan_id,
                "time": local_time,
                "utc_time": utc_time,
                "portions": portions,
                "days": days_str,
                "repeat_day": local_days,
            })
            summary_lines.append(f"• {local_time} - {portion_str} ({days_str})")
            total_daily_portions += portions

        formatted_schedules.sort(key=lambda x: x.get("time", ""))

        attrs: dict[str, Any] = {
            "total_plans": len(plans),
            "total_daily_portions": total_daily_portions,
            "schedules": formatted_schedules,
            "schedule_summary": (
                "\n".join(summary_lines)
                if summary_lines
                else "No schedules configured"
            ),
        }

        if next_plan and next_dt:
            next_utc = next_plan.get("executionTime", "")
            next_days = next_plan.get("repeatDay") or [1, 2, 3, 4, 5, 6, 7]
            try:
                next_local_time, _ = utc_to_local_time(next_utc, next_days)
            except Exception:
                next_local_time = next_utc

            attrs["next_meal_time"] = next_local_time
            attrs["next_meal_portions"] = next_plan.get("grainNum", 1)
            attrs["next_meal_plan_id"] = next_plan.get("planId")

        return next_dt, attrs


class PLAF301FoodCheckSensor(PetlibroCoordinatorEntityBase, SensorEntity):  # pyright: ignore[reportIncompatibleVariableOverride]
    """Sensor showing when the next scheduled food check is due."""

    _attr_has_entity_name = True
    _attr_name = "Next Food Check"
    _attr_device_class = SensorDeviceClass.TIMESTAMP

    def __init__(
        self,
        coordinator: PetlibroCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the food check sensor."""
        super().__init__(coordinator)
        self._attr_unique_id = (
            f"{entry.data['petlibro_serial_number']}_next_food_check"
        )
        self._feeder = coordinator.feeder

    def _handle_coordinator_update(self) -> None:
        super()._handle_coordinator_update()
        dt = self._get_native_value
        self._attr_native_value = self._get_native_value
        self._attr_extra_state_attributes = self._get_extra_state_attributes(dt)
        self._attr_icon = self._icon

    @property
    def _get_native_value(self) -> datetime | None:
        """Return the UTC datetime when the next food check is due."""
        if not self.coordinator.data:
            return None
        ts = self.coordinator.data.get("next_food_check_timestamp")
        if ts is None or ts <= 0:
            return None
        return datetime.fromtimestamp(ts, tz=UTC)

    @property
    def _icon(self) -> str:
        """Return alert icon when food check is due, clock icon otherwise."""
        if (self.coordinator.data or {}).get("needs_food_check", False):
            return "mdi:calendar-alert"
        return "mdi:calendar-clock"

    def _get_extra_state_attributes(
        self, dt: datetime | None
    ) -> dict[str, Any]:
        """Return additional food check status attributes."""
        if not self.coordinator.data:
            return {}

        days_remaining = (
            max(0, round((dt - datetime.now(UTC)).total_seconds() / 86400))
            if dt is not None
            else None
        )
        last_reset_ts = self.coordinator.data.get("food_check_last_reset")
        last_reset = (
            datetime.fromtimestamp(last_reset_ts, tz=UTC).isoformat()
            if last_reset_ts is not None and last_reset_ts > 0
            else None
        )
        return {
            "needs_food_check": self.coordinator.data.get(
                "needs_food_check", False
            ),
            "days_remaining": days_remaining,
            "interval_days": self.coordinator.data.get(
                "food_check_interval_days"
            ),
            "last_reset": last_reset,
        }
