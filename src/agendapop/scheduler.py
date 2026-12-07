"""Decide quais lembretes disparar comparando o relógio de parede com o estado salvo.

Não usa timers longos: o app chama ``due()`` a cada tick, então uma suspensão
apenas atrasa o próximo tick, e lembretes vencidos do mesmo evento viram um só.
"""
from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass
from datetime import datetime, time, timedelta
from pathlib import Path

from .models import Event
from .timeutil import local_tz

log = logging.getLogger(__name__)
ALL_DAY_HOUR = 9


@dataclass(frozen=True)
class Reminder:
    event: Event
    offset_min: int  # 0 = começando/começou


class Scheduler:
    def __init__(self, state_path: Path, offsets_min: list[int], notify_all_day: bool = False):
        self.state_path = Path(state_path)
        self.offsets_min = list(offsets_min)
        self.notify_all_day = notify_all_day
        self._shown: dict[str, dict] = {}
        self._snoozed: dict[str, dict] = {}
        self._load()

    # --- estado ---------------------------------------------------------
    def _load(self) -> None:
        try:
            data = json.loads(self.state_path.read_text(encoding="utf-8"))
            self._shown = dict(data.get("shown", {}))
            self._snoozed = dict(data.get("snoozed", {}))
        except FileNotFoundError:
            pass
        except (ValueError, AttributeError):
            log.warning("estado corrompido em %s; recomeçando", self.state_path)

    def _save(self) -> None:
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.state_path.with_suffix(".tmp")
        tmp.write_text(json.dumps({"shown": self._shown, "snoozed": self._snoozed}), encoding="utf-8")
        os.replace(tmp, self.state_path)

    # --- regras -----------------------------------------------------------
    def _all_day_fire(self, event: Event) -> datetime:
        day = event.start.astimezone(local_tz()).date()
        return datetime.combine(day, time(ALL_DAY_HOUR), tzinfo=local_tz())

    def _candidate(self, event: Event, now: datetime) -> int | None:
        if event.all_day:
            if not self.notify_all_day or now < self._all_day_fire(event):
                return None
            return 0
        passed = [o for o in self.offsets_min if now >= event.start - timedelta(minutes=o)]
        return min(passed) if passed else None

    def due(self, events: list[Event], now: datetime) -> list[Reminder]:
        out = []
        for event in events:
            if event.declined or now >= event.active_until:
                continue
            offset = self._candidate(event, now)
            if offset is None:
                continue
            snooze = self._snoozed.get(event.key)
            if snooze is not None:
                if now < datetime.fromisoformat(snooze["until"]):
                    continue
                out.append(Reminder(event, offset))
                continue
            shown = self._shown.get(event.key)
            if shown is not None and shown["offset"] <= offset:
                continue
            out.append(Reminder(event, offset))
        return out

    def mark_shown(self, reminder: Reminder) -> None:
        key = reminder.event.key
        prev = self._shown.get(key, {}).get("offset")
        offset = reminder.offset_min if prev is None else min(prev, reminder.offset_min)
        self._shown[key] = {"offset": offset, "end": reminder.event.end.isoformat()}
        self._snoozed.pop(key, None)
        self._save()

    def mark_done(self, event: Event) -> None:
        """Usuário entrou na reunião: nenhum aviso a mais para este evento."""
        self._shown[event.key] = {"offset": -1, "end": event.end.isoformat()}
        self._snoozed.pop(event.key, None)
        self._save()

    def snooze(self, event: Event, minutes: int, now: datetime) -> None:
        self._snoozed[event.key] = {"until": (now + timedelta(minutes=minutes)).isoformat(),
                                    "end": event.end.isoformat()}
        self._save()

    def prune(self, now: datetime) -> None:
        limit = now - timedelta(days=1)
        for table in (self._shown, self._snoozed):
            for key in [k for k, v in table.items() if datetime.fromisoformat(v["end"]) < limit]:
                del table[key]
        self._save()
