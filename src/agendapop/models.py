from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

MIN_ACTIVE = timedelta(minutes=5)


@dataclass(frozen=True)
class Event:
    uid: str
    calendar: str
    title: str
    start: datetime
    end: datetime
    all_day: bool
    meeting_url: str | None = None
    location: str = ""
    description: str = ""
    html_link: str | None = None
    declined: bool = False
    platform: str | None = None

    @property
    def key(self) -> str:
        return f"{self.uid}@{self.start.isoformat()}"

    @property
    def active_until(self) -> datetime:
        """Fim usado para avisos: eventos sem duração continuam ativos por alguns minutos."""
        return max(self.end, self.start + MIN_ACTIVE)
