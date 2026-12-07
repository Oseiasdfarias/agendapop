from __future__ import annotations

import math
from datetime import datetime


def countdown_text(start: datetime, now: datetime) -> str:
    secs = (start - now).total_seconds()
    if secs > 59:
        mins = math.ceil(secs / 60)
        if mins >= 60:
            h, m = divmod(mins, 60)
            return f"em {h} h {m} min" if m else f"em {h} h"
        return f"em {mins} min"
    if secs > 0:
        return f"em {int(secs)} s"
    late = int(-secs // 60)
    return "começando agora" if late < 1 else f"começou há {late} min"


def sync_summary(events, error: str | None, now: datetime) -> tuple[bool, str, str]:
    """Texto do aviso que confirma (ou não) a conexão depois de salvar as configurações."""
    if error:
        return False, "✗ Não foi possível sincronizar", error.split(": ", 1)[-1]
    upcoming = sorted((e for e in events if e.end > now and not e.declined), key=lambda e: e.start)
    if not upcoming:
        return True, "✓ Agenda conectada", "Nenhum evento nos próximos 7 dias"
    from .timeutil import local_tz

    nxt = next((e for e in upcoming if e.start > now), upcoming[0])
    when = nxt.start.astimezone(local_tz()).strftime("%d/%m %H:%M")
    n = len(upcoming)
    return True, "✓ Agenda conectada", f"{n} evento{'s' if n != 1 else ''} nos próximos 7 dias · próximo: {when} {nxt.title}"


WEEKDAYS = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]


def upcoming_rows(events, now: datetime) -> list[tuple[str, str, str, str | None]]:
    """Linhas da lista "Próximos": (quando, título, link/plataforma, url para abrir)."""
    from .timeutil import local_tz

    rows = []
    for e in sorted(events, key=lambda e: e.start):
        if e.end <= now or e.declined:
            continue
        start = e.start.astimezone(local_tz())
        when = WEEKDAYS[start.weekday()] + start.strftime(" %d/%m ") + ("dia todo" if e.all_day else start.strftime("%H:%M"))
        if e.meeting_url:
            label, url = e.platform or "link", e.meeting_url
        elif e.html_link:
            label, url = "sem link (abre o evento)", e.html_link
        else:
            label, url = "sem link", None
        rows.append((when, e.title, label, url))
    return rows
