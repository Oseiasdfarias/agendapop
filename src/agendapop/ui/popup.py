"""Janela de aviso: sem borda, sempre no topo, fica até o usuário agir."""
from __future__ import annotations

import shutil
import subprocess
import sys
from datetime import datetime, timedelta, timezone

from PySide6.QtCore import QRect, Qt, QTimer, Signal
from PySide6.QtGui import QFontMetrics, QGuiApplication, QPainter
from PySide6.QtWidgets import QStyle, QStyleOption
from PySide6.QtWidgets import QApplication, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from ..models import Event
from ..scheduler import Reminder
from ..text import countdown_text
from ..timeutil import local_tz

WIDTH = 380
MARGIN = 12
GAP = 8
SOUNDS = [
    "/usr/share/sounds/freedesktop/stereo/message-new-instant.oga",
    "/usr/share/sounds/freedesktop/stereo/bell.oga",
]


def play_sound() -> None:
    from pathlib import Path

    player = shutil.which("paplay") or shutil.which("pw-play")
    sound = next((s for s in SOUNDS if Path(s).exists()), None)
    if player and sound:
        subprocess.Popen([player, sound], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        QApplication.beep()


def _hhmm(dt: datetime) -> str:
    return dt.astimezone(local_tz()).strftime("%H:%M")


class Popup(QWidget):
    joined = Signal(object)     # Event
    snoozed = Signal(object)    # Event
    dismissed = Signal(object)  # Event

    def __init__(self, reminder: Reminder, snooze_min: int):
        flags = Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
        if sys.platform.startswith("linux") and QGuiApplication.platformName() == "xcb":
            # fora do gerenciador de janelas: aparece em qualquer workspace (como o dunst)
            flags |= Qt.X11BypassWindowManagerHint
        super().__init__(None, flags)
        self.setObjectName("Popup")
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_StyledBackground)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setFixedWidth(WIDTH)
        self.event_ = reminder.event
        ev = reminder.event

        self.title = QLabel(self, objectName="title")
        self.title.ensurePolished()  # aplica a fonte do tema antes de medir
        self.title.setText(QFontMetrics(self.title.font()).elidedText(ev.title, Qt.ElideRight, WIDTH - 24))
        self.title.setToolTip(ev.title)
        self.countdown = QLabel(objectName="countdown")
        close = QPushButton("×", objectName="close", clicked=self._dismiss)
        close.setToolTip("Dispensar (Esc)")
        close.setCursor(Qt.PointingHandCursor)

        head = QHBoxLayout()
        head.addWidget(self.countdown)
        head.addStretch(1)
        head.addWidget(close)

        when = "dia inteiro" if ev.all_day else f"{_hhmm(ev.start)}–{_hhmm(ev.end)}"
        parts = [when, ev.platform or (ev.location if ev.location else None), ev.calendar]
        meta = QLabel(" · ".join(p for p in parts if p), objectName="meta")
        meta.setWordWrap(True)

        buttons = QHBoxLayout()
        buttons.setSpacing(6)
        if ev.meeting_url:
            join = QPushButton(f"Entrar", objectName="join", clicked=self._join)
            join.setToolTip(ev.meeting_url)
            join.setCursor(Qt.PointingHandCursor)
            buttons.addWidget(join)
        elif ev.html_link:
            buttons.addWidget(QPushButton("Abrir evento", clicked=self._join))
        buttons.addWidget(QPushButton(f"Adiar {snooze_min} min", clicked=self._snooze))
        buttons.addStretch(1)
        buttons.addWidget(QPushButton("OK", clicked=self._dismiss))

        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 8, 8, 10)
        lay.setSpacing(4)
        lay.addLayout(head)
        lay.addWidget(self.title)
        lay.addWidget(meta)
        lay.addSpacing(4)
        lay.addLayout(buttons)

        self._timer = QTimer(self, interval=1000, timeout=self._refresh)
        self._timer.start()
        self._refresh()

    def _refresh(self) -> None:
        now = datetime.now(timezone.utc)
        state = "now" if now >= self.event_.start - timedelta(minutes=1) else "soon"
        if self.property("state") != state:
            self.setProperty("state", state)
            self.style().unpolish(self)
            self.style().polish(self)
            for w in self.findChildren(QLabel):
                w.style().unpolish(w)
                w.style().polish(w)
        self.countdown.setText(countdown_text(self.event_.start, now).upper())
        if now >= self.event_.active_until:
            self._dismiss()

    def _join(self) -> None:
        self.joined.emit(self.event_)
        self.close()

    def _snooze(self) -> None:
        self.snoozed.emit(self.event_)
        self.close()

    def _dismiss(self) -> None:
        self.dismissed.emit(self.event_)
        self.close()

    def paintEvent(self, _e):  # noqa: N802 - necessário para o QSS desenhar a borda
        opt = QStyleOption()
        opt.initFrom(self)
        p = QPainter(self)
        self.style().drawPrimitive(QStyle.PE_Widget, opt, p, self)

    def keyPressEvent(self, e):  # noqa: N802
        if e.key() == Qt.Key_Escape:
            self._dismiss()
        else:
            super().keyPressEvent(e)


class PopupManager:
    """Empilha os popups num canto da tela e evita duplicar o mesmo evento."""

    def __init__(self, on_join, on_snooze):
        self.on_join, self.on_snooze = on_join, on_snooze
        self.corner = "top-right"
        self.snooze_min = 5
        self.sound = True
        self._open: dict[str, Popup] = {}

    def show(self, reminder: Reminder) -> None:
        key = reminder.event.key
        if key in self._open:
            self._open[key].raise_()
        else:
            p = Popup(reminder, self.snooze_min)
            p.joined.connect(self.on_join)
            p.snoozed.connect(self.on_snooze)
            p.destroyed.connect(lambda *_, k=key: self._closed(k))
            self._open[key] = p
            p.adjustSize()
            p.show()
        self._layout()
        if self.sound:
            play_sound()

    def _closed(self, key: str) -> None:
        self._open.pop(key, None)
        self._layout()

    def close_all(self) -> None:
        for p in list(self._open.values()):
            p.close()

    def _layout(self) -> None:
        screen = QGuiApplication.primaryScreen()
        if screen is None:
            return
        area: QRect = screen.availableGeometry()
        top = "top" in self.corner
        right = "right" in self.corner
        y = area.top() + MARGIN if top else area.bottom() - MARGIN
        for p in self._open.values():
            p.adjustSize()
            h = p.sizeHint().height()
            x = area.right() - MARGIN - WIDTH if right else area.left() + MARGIN
            if top:
                p.move(x, y)
                y += h + GAP
            else:
                y -= h
                p.move(x, y)
                y -= GAP
