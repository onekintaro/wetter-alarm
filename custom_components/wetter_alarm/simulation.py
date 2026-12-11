"""Local, isolated alert simulations; never replace production weather data."""
from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Callable

DEVELOPER_MODE = "developer_mode"
SIMULATION = "simulation"
SCENARIOS = (
    "wind",
    "hail",
    "snow",
    "rain",
    "thunderstorm",
    "flood",
    "forest_fire",
    "ice",
    "no_alerts",
    "api_error",
)


@dataclass(frozen=True)
class SimulatedAlert:
    scenario: str
    priority: int
    start: datetime
    end: datetime

    @property
    def has_alert(self) -> bool:
        return self.scenario not in ("no_alerts", "api_error")


class Simulation:
    """One in-memory test session per config entry, with automatic expiry."""

    def __init__(self, enabled: bool = False):
        self.enabled = enabled
        self.alert: SimulatedAlert | None = None
        self._timer: asyncio.TimerHandle | None = None
        self._listeners: list[Callable[[], None]] = []

    def listen(self, listener: Callable[[], None]) -> Callable[[], None]:
        self._listeners.append(listener)
        def unsubscribe():
            if listener in self._listeners:
                self._listeners.remove(listener)
        return unsubscribe

    def _notify(self) -> None:
        for listener in tuple(self._listeners):
            listener()

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = enabled
        if not enabled:
            self.clear()
        else:
            self._notify()

    def start(self, scenario: str, priority: int, duration_minutes: int) -> None:
        if not self.enabled:
            raise ValueError("Enable developer mode first")
        if (
            scenario not in SCENARIOS
            or priority not in (1, 2, 3)
            or not 1 <= duration_minutes <= 120
        ):
            raise ValueError("Invalid simulation parameters")
        loop = asyncio.get_running_loop()
        self._cancel_timer()
        now = datetime.now(timezone.utc)
        self.alert = SimulatedAlert(
            scenario, priority, now, now + timedelta(minutes=duration_minutes)
        )
        self._timer = loop.call_later(duration_minutes * 60, self.clear)
        self._notify()

    def _cancel_timer(self) -> None:
        if self._timer is not None:
            self._timer.cancel()
            self._timer = None

    def clear(self) -> None:
        self._cancel_timer()
        self.alert = None
        self._notify()

    def close(self) -> None:
        self._listeners.clear()
        self.clear()
