"""Tela de configurações."""
from __future__ import annotations

import shutil
import sys
import threading
from pathlib import Path

from PySide6.QtCore import QDir, QObject, Qt, QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (QButtonGroup, QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFileDialog,
                               QFormLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
                               QPlainTextEdit, QPushButton, QRadioButton, QSpinBox, QTabWidget, QTreeWidget,
                               QTreeWidgetItem, QVBoxLayout,
                               QWidget)

from .. import autostart
from ..config import Config
from ..secrets import get_secret, set_secret
from .icons import app_icon
from .theme import THEMES

CORNERS = {"top-right": "Canto superior direito", "top-left": "Canto superior esquerdo",
           "bottom-right": "Canto inferior direito", "bottom-left": "Canto inferior esquerdo"}
HELP_OAUTH = ("Crie uma credencial “App para computador” no Google Cloud Console "
              "(API Google Calendar ativada) e aponte o arquivo JSON aqui. Passo a passo no README.")
HELP_ICAL = ("Google Agenda → Configurações → sua agenda → “Endereço secreto no formato iCal”. "
             "Uma URL por linha. Mudanças podem levar alguns minutos para aparecer.")


def hint(text: str) -> QLabel:
    lab = QLabel(text, objectName="hint")
    lab.setWordWrap(True)
    lab.setOpenExternalLinks(True)
    return lab


class _Bridge(QObject):
    done = Signal(object, object)  # resultado, erro


def run_in_thread(fn, callback) -> None:
    """Executa fn fora da thread da interface e chama callback(resultado, erro) nela."""
    bridge = _Bridge()
    bridge.done.connect(callback)

    def work():
        try:
            bridge.done.emit(fn(), None)
        except Exception as exc:  # mostrado na tela
            bridge.done.emit(None, exc)

    run_in_thread._keep = getattr(run_in_thread, "_keep", set())
    run_in_thread._keep.add(bridge)
    bridge.done.connect(lambda *_: run_in_thread._keep.discard(bridge))
    threading.Thread(target=work, daemon=True).start()


def secret_start_dir(current: str) -> Path:
    """Pasta inicial do seletor do JSON: a do valor atual, a de config (se tiver .json) ou Downloads."""
    if current and Path(current).expanduser().parent.is_dir():
        return Path(current).expanduser().parent
    from .. import paths

    cfg = paths.config_dir()
    if any(cfg.glob("*.json")):
        return cfg
    return Path.home() / "Downloads"


def default_secret_path() -> str:
    from .. import paths

    f = paths.config_dir() / "client_secret.json"
    return str(f) if f.is_file() else ""


def _exec_path() -> str:
    found = shutil.which("agendapop")
    return found or f"{sys.executable} -m agendapop"


class SettingsDialog(QDialog):
    saved = Signal(object)  # Config
    sync_requested = Signal()

    def __init__(self, config: Config):
        super().__init__()
        self.setObjectName("Settings")
        self.setWindowTitle("agendapop — configurações")
        self.setWindowIcon(app_icon())
        self.setMinimumWidth(660)
        self.config = Config(**vars(config))

        tabs = self.tabs = QTabWidget()
        tabs.addTab(self._tab_account(), "Conta")
        tabs.addTab(self._tab_upcoming(), "Próximos")
        tabs.addTab(self._tab_calendars(), "Agendas")
        tabs.addTab(self._tab_alerts(), "Avisos")
        tabs.addTab(self._tab_look(), "Aparência")
        tabs.addTab(self._tab_ai(), "IA")
        tabs.addTab(self._tab_system(), "Sistema")

        box = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        box.button(QDialogButtonBox.Save).setText("Salvar")
        box.button(QDialogButtonBox.Cancel).setText("Cancelar")
        box.accepted.connect(self._save)
        box.rejected.connect(self.reject)

        lay = QVBoxLayout(self)
        lay.addWidget(tabs)
        lay.addWidget(box)
        self._source_changed()
        self._refresh_status()

    # --- Conta --------------------------------------------------------------
    def _tab_account(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        self.rb_google = QRadioButton("Google Agenda (OAuth) — recomendado")
        self.rb_ical = QRadioButton("URL iCal secreta — mais simples")
        grp = QButtonGroup(w)
        grp.addButton(self.rb_google)
        grp.addButton(self.rb_ical)
        (self.rb_google if self.config.source == "google" else self.rb_ical).setChecked(True)
        self.rb_google.toggled.connect(self._source_changed)
        lay.addWidget(self.rb_google)
        lay.addWidget(self.rb_ical)

        self.google_box = QWidget()
        g = QVBoxLayout(self.google_box)
        g.setContentsMargins(18, 4, 0, 4)
        row = QHBoxLayout()
        self.secret_path = QLineEdit(self.config.client_secret_path or default_secret_path())
        self.secret_path.setPlaceholderText("client_secret_….json")
        row.addWidget(self.secret_path)
        row.addWidget(QPushButton("Escolher…", clicked=self._pick_secret))
        g.addLayout(row)
        g.addWidget(hint(HELP_OAUTH))
        row2 = QHBoxLayout()
        self.btn_connect = QPushButton("Conectar conta Google", clicked=self._connect)
        self.btn_disconnect = QPushButton("Desconectar", clicked=self._disconnect)
        row2.addWidget(self.btn_connect)
        row2.addWidget(self.btn_disconnect)
        row2.addStretch(1)
        g.addLayout(row2)
        self.status = QLabel()
        g.addWidget(self.status)
        lay.addWidget(self.google_box)

        self.ical_box = QWidget()
        i = QVBoxLayout(self.ical_box)
        i.setContentsMargins(18, 4, 0, 4)
        self.ical_urls = QPlainTextEdit("\n".join(self.config.ical_urls))
        self.ical_urls.setPlaceholderText("https://calendar.google.com/calendar/ical/…/private-…/basic.ics")
        self.ical_urls.setFixedHeight(80)
        i.addWidget(self.ical_urls)
        i.addWidget(hint(HELP_ICAL))
        lay.addWidget(self.ical_box)
        lay.addStretch(1)
        return w

    def _source_changed(self) -> None:
        google = self.rb_google.isChecked()
        self.google_box.setEnabled(google)
        self.ical_box.setEnabled(not google)

    def _pick_secret(self) -> None:
        dlg = QFileDialog(self, "Credencial OAuth", str(secret_start_dir(self.secret_path.text().strip())),
                          "JSON (*.json)")
        dlg.setFileMode(QFileDialog.ExistingFile)
        dlg.setOption(QFileDialog.DontUseNativeDialog, True)
        dlg.setFilter(dlg.filter() | QDir.Hidden)  # mostra ~/.config e outras pastas ocultas
        path = dlg.selectedFiles()[0] if dlg.exec() else ""
        if path:
            self.secret_path.setText(path)

    def _google(self):
        from ..sources.google import GoogleSource

        return GoogleSource(self.secret_path.text().strip())

    def _refresh_status(self) -> None:
        ok = self._google().is_authorized()
        self.status.setObjectName("ok" if ok else "hint")
        self.status.setText("✓ Conta conectada" if ok else "Conta não conectada")
        self.status.style().unpolish(self.status)
        self.status.style().polish(self.status)
        self.btn_disconnect.setEnabled(ok)

    def _set_error(self, label: QLabel, msg: str) -> None:
        label.setObjectName("err")
        label.setText(msg)
        label.style().unpolish(label)
        label.style().polish(label)

    def _connect(self) -> None:
        path = self.secret_path.text().strip()
        if not path or not Path(path).is_file():
            self._set_error(self.status, "Escolha primeiro o arquivo JSON da credencial.")
            return
        self.btn_connect.setText("Conectar de novo")
        self.status.setObjectName("hint")
        self.status.setText("Abrindo o navegador… conclua o login lá. Se o Google bloquear, corrija e clique de novo.")
        self.status.style().unpolish(self.status)
        self.status.style().polish(self.status)

        def done(_res, err):
            if self._google().is_authorized():  # vale também se uma tentativa anterior concluiu
                self._refresh_status()
                self.btn_connect.setText("Conectar conta Google")
                self._load_calendars()
            elif err:
                self._set_error(self.status, f"Falhou: {err}")

        run_in_thread(self._google().authorize, done)

    def _disconnect(self) -> None:
        self._google().disconnect()
        self._refresh_status()

    # --- Próximos --------------------------------------------------------------
    def _tab_upcoming(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        self.upcoming = QTreeWidget()
        self.upcoming.setHeaderLabels(["Quando", "Evento", "Link"])
        self.upcoming.setRootIsDecorated(False)
        self.upcoming.setColumnWidth(0, 130)
        self.upcoming.setColumnWidth(1, 310)
        self.upcoming.itemDoubleClicked.connect(self._open_row)
        lay.addWidget(self.upcoming)
        row = QHBoxLayout()
        self.upcoming_status = QLabel(objectName="hint")
        row.addWidget(self.upcoming_status, 1)
        row.addWidget(QPushButton("Sincronizar agora", clicked=self._ask_sync))
        lay.addLayout(row)
        lay.addWidget(hint("Próximos 7 dias das agendas marcadas. Duplo clique abre o link. "
                           "Sem link? Cole o endereço da transmissão na descrição do evento."))
        return w

    def _ask_sync(self) -> None:
        self.upcoming_status.setText("Sincronizando…")
        self.sync_requested.emit()

    def set_events(self, events, error: str | None = None) -> None:
        from datetime import datetime, timezone

        from ..text import upcoming_rows

        self.upcoming.clear()
        rows = upcoming_rows(events, datetime.now(timezone.utc))
        for when, title, label, url in rows:
            it = QTreeWidgetItem([when, title, label])
            it.setToolTip(1, title)
            it.setToolTip(2, url or "")
            it.setData(0, Qt.UserRole, url)
            self.upcoming.addTopLevelItem(it)
        msg = f"{len(rows)} evento{'s' if len(rows) != 1 else ''}"
        self.upcoming_status.setText(f"{msg} · última sincronização falhou: {error}" if error else msg)

    def _open_row(self, item, _col) -> None:
        url = item.data(0, Qt.UserRole)
        if url:
            QDesktopServices.openUrl(QUrl(url))

    # --- Agendas ------------------------------------------------------------
    def _tab_calendars(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(hint("Marque as agendas que devem gerar avisos (só no modo Google)."))
        self.cal_list = QListWidget()
        for cid in self.config.calendars:
            self._add_cal(cid, "Agenda principal" if cid == "primary" else cid, True)
        lay.addWidget(self.cal_list)
        self.cal_status = QLabel(objectName="hint")
        row = QHBoxLayout()
        row.addWidget(QPushButton("Carregar agendas da conta", clicked=self._load_calendars))
        row.addWidget(self.cal_status, 1)
        lay.addLayout(row)
        return w

    def _add_cal(self, cid: str, name: str, checked: bool) -> None:
        it = QListWidgetItem(name)
        it.setData(Qt.UserRole, cid)
        it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
        it.setCheckState(Qt.Checked if checked else Qt.Unchecked)
        self.cal_list.addItem(it)

    def _load_calendars(self) -> None:
        self.cal_status.setText("Carregando…")
        selected = set(self._checked_calendars())

        def done(res, err):
            if err:
                self.cal_status.setText(f"Erro: {err}")
                return
            self.cal_list.clear()
            primary_selected = "primary" in selected
            for i, (cid, name) in enumerate(res):
                self._add_cal(cid, name, cid in selected or (i == 0 and primary_selected))
            self.cal_status.setText(f"{len(res)} agendas")

        def fetch():
            src = self._google()
            cals = src.list_calendars()
            primary = src.service().calendarList().get(calendarId="primary").execute()["id"]
            return sorted(cals, key=lambda c: c[0] != primary)

        run_in_thread(fetch, done)

    def _checked_calendars(self) -> list[str]:
        out = []
        for i in range(self.cal_list.count()):
            it = self.cal_list.item(i)
            if it.checkState() == Qt.Checked:
                out.append(it.data(Qt.UserRole))
        return out

    # --- Avisos -------------------------------------------------------------
    def _tab_alerts(self) -> QWidget:
        w = QWidget()
        f = QFormLayout(w)
        self.offsets = QLineEdit(", ".join(str(o) for o in self.config.offsets_min))
        f.addRow("Avisar (minutos antes)", self.offsets)
        f.addRow("", hint("Separe por vírgula. 0 = no horário de início."))
        self.snooze = QSpinBox(minimum=1, maximum=120, value=self.config.snooze_min, suffix=" min")
        f.addRow("Adiar por", self.snooze)
        self.sync_min = QSpinBox(minimum=1, maximum=60, value=self.config.sync_min, suffix=" min")
        f.addRow("Sincronizar a cada", self.sync_min)
        self.corner = QComboBox()
        for k, v in CORNERS.items():
            self.corner.addItem(v, k)
        self.corner.setCurrentIndex(list(CORNERS).index(self.config.corner) if self.config.corner in CORNERS else 0)
        f.addRow("Posição", self.corner)
        self.sound = QCheckBox("Tocar som", checked=self.config.sound)
        f.addRow("", self.sound)
        self.all_day = QCheckBox("Avisar eventos de dia inteiro (às 9h)", checked=self.config.notify_all_day)
        f.addRow("", self.all_day)
        return w

    # --- Aparência ------------------------------------------------------------
    def _tab_look(self) -> QWidget:
        w = QWidget()
        f = QFormLayout(w)
        self.theme = QComboBox()
        for k, v in THEMES.items():
            self.theme.addItem(v, k)
        self.theme.setCurrentIndex(list(THEMES).index(self.config.theme) if self.config.theme in THEMES else 0)
        f.addRow("Tema", self.theme)
        self.btn_preview = QPushButton("Mostrar aviso de teste")
        f.addRow("", self.btn_preview)
        return w

    # --- IA -----------------------------------------------------------------
    def _tab_ai(self) -> QWidget:
        w = QWidget()
        f = QFormLayout(w)
        self.ai_on = QCheckBox("Usar OpenAI para achar links que as regras não encontram",
                               checked=self.config.ai_enabled)
        f.addRow(self.ai_on)
        self.ai_key = QLineEdit(get_secret("openai_key") or "")
        self.ai_key.setEchoMode(QLineEdit.Password)
        self.ai_key.setPlaceholderText("sk-…")
        f.addRow("Chave da API", self.ai_key)
        self.ai_model = QLineEdit(self.config.ai_model)
        f.addRow("Modelo", self.ai_model)
        f.addRow(hint("Opcional. Só é chamada para eventos com link na descrição que não seja de "
                      "Meet/Zoom/Teams/etc. O resultado fica em cache; o custo é de centavos por mês. "
                      "Requer o extra: pipx install 'agendapop[ai]'."))
        return w

    # --- Sistema --------------------------------------------------------------
    def _tab_system(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        supported = sys.platform.startswith("linux")
        installed = supported and autostart.is_installed()
        self.autostart = QCheckBox("Iniciar com o sistema", checked=installed)
        self.autostart.setEnabled(supported)
        lay.addWidget(self.autostart)
        if not supported:
            lay.addWidget(hint("Ainda não disponível neste sistema."))
        from .. import paths

        lay.addWidget(hint(f"Configuração: {paths.config_dir()}\nEstado e log: {paths.state_dir()}"))
        lay.addStretch(1)
        return w

    # --- salvar ---------------------------------------------------------------
    def _save(self) -> None:
        if self.rb_google.isChecked() and not self._google().is_authorized():
            self.tabs.setCurrentIndex(0)
            self._set_error(self.status, "Conecte a conta Google antes de salvar (botão acima).")
            return
        if self.rb_ical.isChecked() and not self.ical_urls.toPlainText().strip():
            self.tabs.setCurrentIndex(0)
            self._set_error(self.status, "Cole pelo menos uma URL iCal antes de salvar.")
            return
        c = self.config
        c.source = "google" if self.rb_google.isChecked() else "ical"
        c.client_secret_path = self.secret_path.text().strip()
        c.ical_urls = [u.strip() for u in self.ical_urls.toPlainText().splitlines() if u.strip()]
        c.calendars = self._checked_calendars() or ["primary"]
        try:
            offsets = [int(x) for x in self.offsets.text().replace(";", ",").split(",") if x.strip()]
        except ValueError:
            offsets = c.offsets_min
        c.offsets_min = sorted({o for o in offsets if o >= 0}, reverse=True) or [0]
        c.snooze_min = self.snooze.value()
        c.sync_min = self.sync_min.value()
        c.corner = self.corner.currentData()
        c.sound = self.sound.isChecked()
        c.notify_all_day = self.all_day.isChecked()
        c.theme = self.theme.currentData()
        c.ai_enabled = self.ai_on.isChecked()
        c.ai_model = self.ai_model.text().strip() or "gpt-4o-mini"
        set_secret("openai_key", self.ai_key.text().strip() or None)
        c.autostart = self.autostart.isChecked()
        if self.autostart.isEnabled():
            if c.autostart and not autostart.is_installed():
                autostart.install(_exec_path())
            elif not c.autostart and autostart.is_installed():
                autostart.uninstall()
        c.save()
        self.saved.emit(c)
        self.accept()
