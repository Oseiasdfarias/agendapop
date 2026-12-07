from __future__ import annotations

from datetime import date, datetime, time, timezone

from tzlocal import get_localzone


def local_tz():
    return get_localzone()


def to_utc(value: date | datetime) -> tuple[datetime, bool]:
    """Converte date/datetime em datetime UTC aware. Devolve (dt, all_day)."""
    if isinstance(value, datetime):
        if value.tzinfo is None:
            value = value.replace(tzinfo=local_tz())
        return value.astimezone(timezone.utc), False
    return datetime.combine(value, time.min, tzinfo=local_tz()).astimezone(timezone.utc), True
