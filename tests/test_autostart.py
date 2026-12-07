import sys

import pytest

from agendapop import autostart


@pytest.fixture
def calls(monkeypatch):
    seen = []
    monkeypatch.setattr(autostart.subprocess, "run", lambda args, **kw: seen.append(args))
    monkeypatch.setattr(autostart.sys, "platform", "linux")
    return seen


def test_install_writes_service_and_desktop(tmp_path, calls):
    autostart.install("/opt/bin/agendapop", home=tmp_path)
    svc = (tmp_path / ".config/systemd/user/agendapop.service").read_text()
    assert "ExecStart=/opt/bin/agendapop run" in svc
    assert "Restart=on-failure" in svc and "RestartSec=10" in svc
    desk = (tmp_path / ".config/autostart/agendapop.desktop").read_text()
    assert "systemctl --user import-environment DISPLAY XAUTHORITY DBUS_SESSION_BUS_ADDRESS" in desk
    assert "systemctl --user restart agendapop.service" in desk
    assert ["systemctl", "--user", "daemon-reload"] in calls
    assert autostart.is_installed(home=tmp_path)


def test_uninstall(tmp_path, calls):
    autostart.install("/x", home=tmp_path)
    autostart.uninstall(home=tmp_path)
    assert not autostart.is_installed(home=tmp_path)
    assert not (tmp_path / ".config/systemd/user/agendapop.service").exists()


def test_systemctl_missing_is_ok(tmp_path, monkeypatch):
    monkeypatch.setattr(autostart.sys, "platform", "linux")
    def boom(*a, **k):
        raise FileNotFoundError("systemctl")
    monkeypatch.setattr(autostart.subprocess, "run", boom)
    autostart.install("/x", home=tmp_path)
    assert autostart.is_installed(home=tmp_path)


def test_other_platform(tmp_path, monkeypatch):
    monkeypatch.setattr(autostart.sys, "platform", "darwin")
    with pytest.raises(NotImplementedError):
        autostart.install("/x", home=tmp_path)
