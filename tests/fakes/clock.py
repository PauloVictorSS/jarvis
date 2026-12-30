"""Frozen clock for deterministic time-dependent tests."""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

DEFAULT_TIMEZONE = "America/Sao_Paulo"


class FakeClock:
    def __init__(self, now: datetime | None = None, *, timezone: str = DEFAULT_TIMEZONE) -> None:
        zone = ZoneInfo(timezone)
        if now is None:
            self._now = datetime(2026, 12, 30, 12, 0, tzinfo=zone)
            return
        if now.tzinfo is None:
            self._now = now.replace(tzinfo=zone)
            return
        self._now = now.astimezone(zone)

    def now(self) -> datetime:
        return self._now

    def advance(self, delta: timedelta) -> datetime:
        self._now = self._now + delta
        return self._now
