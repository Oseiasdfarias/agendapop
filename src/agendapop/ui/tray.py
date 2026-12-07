"""Ícone na bandeja com os próximos eventos e atalhos."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from PySide6.QtGui import QAction
from PySide6.QtWidgets import QMenu, QSystemTrayIcon

from ..models import Event
from ..timeutil import local_tz
from .icons import app_icon

MAX_ITEMS = 8


def _label(e: Event) -> str:
    start = e.start.astimezone(local_tz())
    today = datetime.now(local_tz()).date()
    when = "dia todo" if e.all_day else start.strftime("%H:%M")
    if start.date() != today:
        when = ("amanhã " if start.date() == today + timedelta(days=1) else start.strftime("%d/%m ")) + (
            "" if e.all_day else start.strftime("%H:%M"))
    mark = "▶ " if e.meeting_url else "   "
    title = e.title if len(e.title) <= 40 else e.title[:39] + "…"
    return f"{mark}{when}  {title}"


class Tray:
    def __init__(self, app):
        self.app = app
        self.icon = QSystemTrayIcon(app_icon())
        self.menu = QMenu()
        self.icon.setContextMenu(self.menu)
        self.icon.activated.connect(self._activated)
        self.update([], None, None)
        self.icon.show()

    @staticmethod
    def available() -> bool:
        return QSystemTrayIcon.isSystemTrayAvailable()

    def _activated(self, reason) -> None:
        if reason == QSystemTrayIcon.Trigger:
            self.menu.popup(self.icon.geometry().center())

    def update(self, events: list[Event], error: str | None, paused_until: datetime | None) -> None:
        now = datetime.now(timezone.utc)
        upcoming = [e for e in events if e.end > now and not e.declined][:MAX_ITEMS]
        m = self.menu
        m.clear()
        head = m.addAction("Próximos eventos" if upcoming else "Nenhum evento nos próximos 7 dias")
        head.setEnabled(False)
        for e in upcoming:
            act = QAction(_label(e), m)
            act.setToolTip(e.meeting_url or e.html_link or "")
            target = e.meeting_url or e.html_link
            if target:
                act.triggered.connect(lambda _=False, u=target: self.app.open_url(u))
            else:
                act.setEnabled(False)
            m.addAction(act)
        m.addSeparator()
        if error:
            err = m.addAction(f"⚠ Falha na sincronização (usando cache)")
            err.setToolTip(error)
            err.setEnabled(False)
        m.addAction("Sincronizar agora", self.app.request_sync)
        pause = m.addMenu("Retomar avisos" if paused_until else "Pausar avisos")
        if paused_until:
            pause.addAction("Retomar agora", lambda: self.app.pause(None))
        else:
            pause.addAction("Por 1 hora", lambda: self.app.pause(timedelta(hours=1)))
            pause.addAction("Por 3 horas", lambda: self.app.pause(timedelta(hours=3)))
            pause.addAction("Até amanhã", lambda: self.app.pause("tomorrow"))
        m.addAction("Configurações…", self.app.open_settings)
        m.addSeparator()
        m.addAction("Sair", self.app.quit)

        nxt = next((e for e in upcoming if e.start > now), None)
        tip = "agendapop"
        if paused_until:
            tip += " (pausado)"
        if nxt:
            tip += f"\nPróximo: {_label(nxt).strip()}"
        self.icon.setToolTip(tip)
        self.icon.setIcon(app_icon(alert=bool(error)))
