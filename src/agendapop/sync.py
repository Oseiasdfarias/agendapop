"""Busca eventos na fonte configurada e mantém um cache em disco para ficar offline."""
from __future__ import annotations

import json
import logging
import threading
from dataclasses import asdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Callable

from . import paths
from .config import Config
from .models import Event
from .secrets import get_secret

log = logging.getLogger(__name__)
BEFORE = timedelta(hours=1)
AFTER = timedelta(days=7)  # avisos só precisam de horas; a semana alimenta a lista "Próximos"

Fetcher = Callable[[Config, datetime, datetime], list[Event]]


def fetch_google(config: Config, start: datetime, end: datetime) -> list[Event]:
    from .sources.google import GoogleSource

    return GoogleSource(config.client_secret_path).fetch(config.calendars or ["primary"], start, end)


def fetch_ical_all(config: Config, start: datetime, end: datetime) -> list[Event]:
    from .sources.ical import fetch_ical

    events: list[Event] = []
    for url in config.ical_urls:
        events.extend(fetch_ical(url, start, end))
    return sorted(events, key=lambda e: e.start)


DEFAULT_FETCHERS: dict[str, Fetcher] = {"google": fetch_google, "ical": fetch_ical_all}


def _to_json(e: Event) -> dict:
    d = asdict(e)
    d["start"], d["end"] = e.start.isoformat(), e.end.isoformat()
    return d


def _from_json(d: dict) -> Event:
    d = dict(d)
    d["start"], d["end"] = datetime.fromisoformat(d["start"]), datetime.fromisoformat(d["end"])
    return Event(**d)


class SyncService:
    def __init__(self, config: Config, cache_path: Path, fetchers: dict[str, Fetcher] | None = None):
        self.config = config
        self.cache_path = Path(cache_path)
        self.fetchers = DEFAULT_FETCHERS if fetchers is None else fetchers
        self.last_error: str | None = None
        self.last_success: datetime | None = None
        self._lock = threading.Lock()
        self._events = self._load()

    def _load(self) -> list[Event]:
        try:
            return [_from_json(d) for d in json.loads(self.cache_path.read_text(encoding="utf-8"))]
        except (FileNotFoundError, ValueError, TypeError, KeyError):
            return []

    def _save(self, events: list[Event]) -> None:
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.cache_path.with_suffix(".tmp")
        tmp.write_text(json.dumps([_to_json(e) for e in events]), encoding="utf-8")
        tmp.replace(self.cache_path)

    def cached(self) -> list[Event]:
        with self._lock:
            return list(self._events)

    def _enrich(self, events: list[Event]) -> list[Event]:
        if not self.config.ai_enabled:
            return events
        key = get_secret("openai_key")
        if not key:
            return events
        try:
            from .ai import LinkAI

            return LinkAI(key, self.config.ai_model, paths.cache_dir() / "ai.json").enrich(events)
        except Exception as exc:
            log.info("IA desativada: %s", exc)
            return events

    def sync(self, now: datetime) -> list[Event]:
        try:
            fetch = self.fetchers[self.config.source]
            events = self._enrich(fetch(self.config, now - BEFORE, now + AFTER))
        except Exception as exc:
            self.last_error = f"{type(exc).__name__}: {exc}"
            log.warning("falha ao sincronizar: %s", self.last_error)
            return self.cached()
        with self._lock:
            self._events = events
            self._save(events)
        self.last_error = None
        self.last_success = now
        return list(events)
