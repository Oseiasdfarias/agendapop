"""Encontra links de reunião em texto livre (location, descrição, HTML)."""
from __future__ import annotations

import html
import re

_URL = re.compile(r"https?://[^\s<>\"'\]]+", re.IGNORECASE)
_TRAILING = ".,;:!?)]}>'\""

PLATFORMS: list[tuple[str, re.Pattern[str]]] = [
    ("Google Meet", re.compile(r"^https?://meet\.google\.com/[a-z0-9-]+", re.I)),
    ("Zoom Events", re.compile(r"^https?://events\.zoom\.us/", re.I)),
    ("Zoom", re.compile(r"^https?://([\w-]+\.)*zoom(gov)?\.us/(j|my|w|s|wc)/", re.I)),
    ("Microsoft Teams", re.compile(r"^https?://teams\.(microsoft|live)\.com/(l/meetup-join|meet)/", re.I)),
    ("Webex", re.compile(r"^https?://([\w-]+\.)*webex\.com/", re.I)),
    ("Jitsi", re.compile(r"^https?://meet\.jit\.si/", re.I)),
    ("Whereby", re.compile(r"^https?://(www\.)?whereby\.com/", re.I)),
    ("GoTo", re.compile(r"^https?://(meet\.goto\.com|(global|app)\.gotomeeting\.com)/", re.I)),
    ("Discord", re.compile(r"^https?://(www\.)?discord\.(gg|com/invite)/", re.I)),
    ("Slack", re.compile(r"^https?://app\.slack\.com/huddle/", re.I)),
    # webinars e eventos online
    ("ON24", re.compile(r"^https?://([\w-]+\.)*on24\.com/", re.I)),
    ("Gather", re.compile(r"^https?://([\w-]+\.)*gather\.town/", re.I)),
    ("YouTube", re.compile(r"^https?://((www|m)\.)?(youtube\.com/(live/|watch\?)|youtu\.be/)", re.I)),
    ("LinkedIn Live", re.compile(r"^https?://(www\.)?linkedin\.com/(events/|video/live/)", re.I)),
    ("StreamYard", re.compile(r"^https?://(www\.)?streamyard\.com/", re.I)),
    ("Livestorm", re.compile(r"^https?://(app\.)?livestorm\.co/", re.I)),
    ("GoTo Webinar", re.compile(r"^https?://([\w-]+\.)*gotowebinar\.com/", re.I)),
    ("Twitch", re.compile(r"^https?://(www\.)?twitch\.tv/", re.I)),
    ("Vimeo", re.compile(r"^https?://(www\.)?vimeo\.com/(event|live)", re.I)),
    ("BigMarker", re.compile(r"^https?://(www\.)?bigmarker\.com/", re.I)),
    ("Airmeet", re.compile(r"^https?://(www\.)?airmeet\.com/", re.I)),
    ("Crowdcast", re.compile(r"^https?://(www\.)?crowdcast\.io/", re.I)),
    ("Hopin", re.compile(r"^https?://(app\.)?hopin\.com/", re.I)),
]


def _clean(url: str) -> str:
    while url and url[-1] in _TRAILING:
        # mantém ")" se a URL tiver "(" correspondente
        if url[-1] == ")" and url.count("(") >= url.count(")"):
            break
        url = url[:-1]
    return url


def platform_of(url: str) -> str | None:
    for name, pattern in PLATFORMS:
        if pattern.match(url):
            return name
    return None


def find_meeting_url(*texts: str | None) -> tuple[str, str] | None:
    """Devolve (url, plataforma) do primeiro link de reunião encontrado, ou None."""
    for text in texts:
        if not text:
            continue
        for match in _URL.finditer(html.unescape(text)):
            url = _clean(match.group(0))
            name = platform_of(url)
            if name:
                return url, name
    return None
