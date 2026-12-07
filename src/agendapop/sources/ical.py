"""Fonte de eventos a partir de uma URL iCal (endereço secreto da Google Agenda)."""
from __future__ import annotations

from datetime import datetime

import icalendar
import recurring_ical_events
import requests

from ..links import find_meeting_url, platform_of
from ..models import Event
from ..timeutil import to_utc


def _text(component, name: str) -> str:
    value = component.get(name)
    return str(value) if value is not None else ""


def _event(component, calendar: str) -> Event | None:
    if _text(component, "STATUS").upper() == "CANCELLED":
        return None
    start, all_day = to_utc(component.decoded("DTSTART"))
    if component.get("DTEND") is not None:
        end, _ = to_utc(component.decoded("DTEND"))
    elif component.get("DURATION") is not None:
        end = start + component.decoded("DURATION")
    else:
        end = start
    location = _text(component, "LOCATION")
    description = _text(component, "DESCRIPTION")
    meeting_url = platform = None
    for candidate in (_text(component, "X-GOOGLE-CONFERENCE"), _text(component, "URL")):
        if candidate and platform_of(candidate):
            meeting_url, platform = candidate, platform_of(candidate)
            break
    if meeting_url is None:
        found = find_meeting_url(location, description)
        if found:
            meeting_url, platform = found
    return Event(
        uid=_text(component, "UID") or f"{start.isoformat()}-{_text(component, 'SUMMARY')}",
        calendar=calendar,
        title=_text(component, "SUMMARY") or "(sem título)",
        start=start,
        end=end,
        all_day=all_day,
        meeting_url=meeting_url,
        platform=platform,
        location=location,
        description=description,
    )


def parse_ical(data: bytes, start: datetime, end: datetime, calendar: str) -> list[Event]:
    cal = icalendar.Calendar.from_ical(data)
    name = calendar or _text(cal, "X-WR-CALNAME") or "iCal"
    out = []
    for component in recurring_ical_events.of(cal).between(start, end):
        ev = _event(component, name)
        if ev is not None:
            out.append(ev)
    return sorted(out, key=lambda e: e.start)


def fetch_ical(url: str, start: datetime, end: datetime, timeout: float = 20) -> list[Event]:
    if url.lower().startswith("webcal://"):
        url = "https://" + url[len("webcal://"):]
    resp = requests.get(url, timeout=timeout, headers={"User-Agent": "agendapop"})
    resp.raise_for_status()
    return parse_ical(resp.content, start, end, calendar="")
