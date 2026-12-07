"""Início automático no Linux: serviço systemd de usuário + entrada XDG autostart.

O XDG autostart garante que roda em sessões como i3 (via dex), onde o
graphical-session.target não ativa; o serviço systemd reinicia o app se cair.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

UNIT = "agendapop.service"

SERVICE = """[Unit]
Description=agendapop - avisos da Google Agenda
After=network-online.target

[Service]
ExecStart={exec_path} run
Restart=on-failure
RestartSec=10

[Install]
WantedBy=default.target
"""

DESKTOP = """[Desktop Entry]
Type=Application
Name=agendapop
Comment=Avisos da Google Agenda
Exec=sh -c "systemctl --user import-environment DISPLAY XAUTHORITY DBUS_SESSION_BUS_ADDRESS; systemctl --user restart agendapop.service"
X-GNOME-Autostart-enabled=true
NoDisplay=true
"""


def _paths(home: Path | None) -> tuple[Path, Path]:
    home = Path(home) if home else Path.home()
    return (home / ".config/systemd/user" / UNIT, home / ".config/autostart/agendapop.desktop")


def _systemctl(*args: str) -> None:
    try:
        subprocess.run(["systemctl", "--user", *args], check=False, capture_output=True)
    except (FileNotFoundError, OSError):
        pass


def _check_platform() -> None:
    if not sys.platform.startswith("linux"):
        raise NotImplementedError("início automático ainda só existe para Linux")


def install(exec_path: str, home: Path | None = None) -> None:
    _check_platform()
    service, desktop = _paths(home)
    service.parent.mkdir(parents=True, exist_ok=True)
    desktop.parent.mkdir(parents=True, exist_ok=True)
    service.write_text(SERVICE.format(exec_path=exec_path), encoding="utf-8")
    desktop.write_text(DESKTOP, encoding="utf-8")
    _systemctl("daemon-reload")


def uninstall(home: Path | None = None) -> None:
    _check_platform()
    for p in _paths(home):
        p.unlink(missing_ok=True)
    _systemctl("daemon-reload")


def is_installed(home: Path | None = None) -> bool:
    return all(p.exists() for p in _paths(home))
