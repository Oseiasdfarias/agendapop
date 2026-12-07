"""Liga tudo: sincronização em segundo plano, tick de lembretes, popups, bandeja e configurações."""
from __future__ import annotations

import logging
import os
import socket
import sys
import threading
from datetime import datetime, time, timedelta, timezone

from PySide6.QtCore import QObject, QTimer, QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import QApplication

from . import paths
from .config import Config
from .models import Event
from .scheduler import Reminder, Scheduler
from .sync import SyncService
from .timeutil import local_tz
from .ui.icons import app_icon
from .ui.popup import PopupManager
from .ui.settings import SettingsDialog
from .ui.theme import stylesheet
from .ui.toast import Toast
from .ui.tray import Tray
from .text import sync_summary

log = logging.getLogger(__name__)
TICK_MS = 15_000
WAKE_GAP = timedelta(seconds=60)
RETRY_AFTER_ERROR = timedelta(minutes=1)


def server_name() -> str:
    uid = os.getuid() if hasattr(os, "getuid") else os.environ.get("USERNAME", "user")
    return f"agendapop-{uid}"


def send_to_running(message: str) -> bool:
    sock = QLocalSocket()
    sock.connectToServer(server_name())
    if not sock.waitForConnected(500):
        return False
    sock.write(message.encode())
    sock.flush()
    sock.waitForBytesWritten(500)
    sock.disconnectFromServer()
    return True


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


class AgendaApp(QObject):
    synced = Signal(list)

    def __init__(self, qapp: QApplication):
        super().__init__()
        self.qapp = qapp
        self.config = Config.load()
        self.sync_service = SyncService(self.config, paths.cache_dir() / "events.json")
        self.scheduler = Scheduler(paths.state_dir() / "state.json", self.config.offsets_min,
                                   self.config.notify_all_day)
        self.popups = PopupManager(on_join=self._join, on_snooze=self._snooze)
        self.events: list[Event] = self.sync_service.cached()
        self.paused_until: datetime | None = None
        self.settings: SettingsDialog | None = None
        self._syncing = False
        self._announce = False
        self._toast = None
        self._next_sync = now_utc()
        self._last_tick = now_utc()
        self._last_prune = now_utc() - timedelta(days=1)
        self.tray = Tray(self) if Tray.available() else None
        if self.tray is None:
            log.warning("bandeja do sistema indisponível; use `agendapop settings` para configurar")
        self._apply_config()
        self.synced.connect(self._on_synced)

        self.server = QLocalServer(self)
        QLocalServer.removeServer(server_name())
        self.server.listen(server_name())
        self.server.newConnection.connect(self._on_message)

        self.timer = QTimer(self, interval=TICK_MS, timeout=self.tick)
        self.timer.start()
        QTimer.singleShot(0, self.tick)
        if not self._configured():
            QTimer.singleShot(300, self.open_settings)

    # --- configuração ---------------------------------------------------------
    def _configured(self) -> bool:
        c = self.config
        if c.source == "ical":
            return bool(c.ical_urls)
        from .sources.google import GoogleSource

        return bool(c.client_secret_path) and GoogleSource(c.client_secret_path).is_authorized()

    def _apply_config(self) -> None:
        c = self.config
        self.qapp.setStyleSheet(stylesheet(c.theme))
        self.sync_service.config = c
        self.scheduler.offsets_min = c.offsets_min
        self.scheduler.notify_all_day = c.notify_all_day
        self.popups.corner, self.popups.snooze_min, self.popups.sound = c.corner, c.snooze_min, c.sound

    def _on_saved(self, config: Config) -> None:
        self.config = config
        self._apply_config()
        self._announce = True  # mostra o resultado da próxima sincronização
        if self._syncing:
            self._next_sync = now_utc()  # sincroniza de novo com a config nova logo em seguida
        else:
            self.request_sync()

    # --- ações -------------------------------------------------------------------
    def open_url(self, url: str) -> None:
        QDesktopServices.openUrl(QUrl(url))

    def open_settings(self) -> None:
        if self.settings is None:
            self.settings = SettingsDialog(self.config)
            self.settings.saved.connect(self._on_saved)
            self.settings.btn_preview.clicked.connect(self.preview)
            self.settings.sync_requested.connect(self.request_sync)
            self.settings.set_events(self.events, self.sync_service.last_error)
            self.settings.finished.connect(lambda *_: setattr(self, "settings", None))
        self.settings.show()
        self.settings.raise_()
        self.settings.activateWindow()

    def preview(self) -> None:
        if self.settings is not None:  # aplica o tema escolhido, ainda sem salvar
            self.qapp.setStyleSheet(stylesheet(self.settings.theme.currentData()))
        start = now_utc() + timedelta(minutes=5)
        ev = Event(uid=f"preview-{start.timestamp()}", calendar="Teste", title="Aviso de teste do agendapop",
                   start=start, end=start + timedelta(minutes=30), all_day=False,
                   meeting_url="https://meet.google.com/", platform="Google Meet")
        self.popups.show(Reminder(ev, 5))

    def pause(self, how) -> None:
        if how is None:
            self.paused_until = None
        elif how == "tomorrow":
            tomorrow = datetime.now(local_tz()).date() + timedelta(days=1)
            self.paused_until = datetime.combine(tomorrow, time(6), tzinfo=local_tz())
        else:
            self.paused_until = now_utc() + how
        self._update_tray()

    def request_sync(self) -> None:
        self._next_sync = now_utc()
        self.tick()

    def quit(self) -> None:
        self.popups.close_all()
        self.qapp.quit()

    def _join(self, event: Event) -> None:
        self.scheduler.mark_done(event)
        url = event.meeting_url or event.html_link
        if url:
            self.open_url(url)

    def _snooze(self, event: Event) -> None:
        self.scheduler.snooze(event, self.config.snooze_min, now_utc())

    def _on_message(self) -> None:
        conn = self.server.nextPendingConnection()
        if conn is None:
            return
        conn.waitForReadyRead(500)
        msg = bytes(conn.readAll()).decode(errors="ignore").strip()
        conn.disconnectFromServer()
        if msg == "settings":
            self.open_settings()
        elif msg == "sync":
            self.request_sync()

    # --- laço principal -------------------------------------------------------------
    def tick(self) -> None:
        now = now_utc()
        if now - self._last_tick > WAKE_GAP:
            log.info("voltou da suspensão (%s parado); sincronizando", now - self._last_tick)
            self._next_sync = now
        self._last_tick = now

        if now >= self._next_sync and not self._syncing:
            self._start_sync(now)

        if self.paused_until and now >= self.paused_until:
            self.paused_until = None
            self._update_tray()
        if not self.paused_until:
            for r in self.scheduler.due(self.events, now):
                log.info("aviso: %s (%s min)", r.event.title, r.offset_min)
                self.popups.show(r)
                self.scheduler.mark_shown(r)

        if now - self._last_prune > timedelta(hours=1):
            self.scheduler.prune(now)
            self._last_prune = now

    def _start_sync(self, now: datetime) -> None:
        self._syncing = True

        def work():
            try:
                events = self.sync_service.sync(now)
            except Exception:  # nunca deixar o app sem sincronizar de novo
                log.exception("erro inesperado na sincronização")
                events = self.sync_service.cached()
            self.synced.emit(events)

        threading.Thread(target=work, daemon=True, name="agendapop-sync").start()

    def _on_synced(self, events: list) -> None:
        self._syncing = False
        self.events = events
        wait = RETRY_AFTER_ERROR if self.sync_service.last_error else timedelta(minutes=self.config.sync_min)
        self._next_sync = now_utc() + wait
        self._update_tray()
        if self.settings is not None:
            self.settings.set_events(events, self.sync_service.last_error)
        if self._announce:
            self._announce = False
            ok, title, detail = sync_summary(events, self.sync_service.last_error, now_utc())
            self._toast = Toast(title, detail, ok, self.config.corner)
            self._toast.show()
        self.tick()

    def _update_tray(self) -> None:
        if self.tray:
            self.tray.update(self.events, self.sync_service.last_error, self.paused_until)


def setup_logging(debug: bool = False) -> None:
    from logging.handlers import RotatingFileHandler

    handlers = [RotatingFileHandler(paths.state_dir() / "agendapop.log", maxBytes=1_000_000, backupCount=2),
                logging.StreamHandler(sys.stderr)]
    logging.basicConfig(level=logging.DEBUG if debug else logging.INFO, handlers=handlers,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    for noisy in ("googleapiclient", "urllib3", "httpx", "openai"):
        logging.getLogger(noisy).setLevel(logging.WARNING)


def run(open_settings: bool = False) -> int:
    socket.setdefaulttimeout(30)  # nenhuma chamada de rede pode travar a sincronização
    qapp = QApplication.instance() or QApplication(sys.argv)
    qapp.setApplicationName("agendapop")
    qapp.setQuitOnLastWindowClosed(False)
    qapp.setWindowIcon(app_icon())
    if send_to_running("settings" if open_settings else "sync"):
        log.info("agendapop já está rodando")
        return 0
    app = AgendaApp(qapp)
    if open_settings:
        QTimer.singleShot(0, app.open_settings)
    return qapp.exec()
