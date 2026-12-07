from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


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
