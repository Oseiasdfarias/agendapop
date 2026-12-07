import stat

import keyring.errors
import pytest

from agendapop import secrets
from agendapop.config import Config


def test_missing_file_gives_defaults(tmp_path):
    c = Config.load(tmp_path / "nao-existe.toml")
    assert c.source == "google"
    assert c.offsets_min == [10, 1, 0]
    assert c.snooze_min == 5 and c.sync_min == 5
    assert c.theme == "macglass" and c.corner == "top-right"
    assert c.ai_model == "gpt-4o-mini" and c.ai_enabled is False


def test_roundtrip(tmp_path):
    p = tmp_path / "c.toml"
    c = Config(source="ical", ical_urls=["https://x/y.ics"], sound=False, calendars=["a", "b"])
    c.save(p)
    assert Config.load(p) == c


def test_unknown_keys_ignored(tmp_path):
    p = tmp_path / "c.toml"
    p.write_text('theme = "light"\nfoo = 1\n')
    c = Config.load(p)
    assert c.theme == "light"


def test_offsets_normalized(tmp_path):
    p = tmp_path / "c.toml"
    p.write_text("offsets_min = [1, 10, 1, 0, -3]\n")
    assert Config.load(p).offsets_min == [10, 1, 0]


@pytest.fixture
def broken_keyring(monkeypatch, tmp_path):
    def boom(*a, **k):
        raise keyring.errors.KeyringError("sem keyring")
    monkeypatch.setattr(secrets.keyring, "get_password", boom)
    monkeypatch.setattr(secrets.keyring, "set_password", boom)
    monkeypatch.setattr(secrets.keyring, "delete_password", boom)
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    return tmp_path


def test_secret_falls_back_to_private_file(broken_keyring):
    secrets.set_secret("openai_key", "sk-123")
    assert secrets.get_secret("openai_key") == "sk-123"
    f = broken_keyring / "agendapop" / "secrets.json"
    assert stat.S_IMODE(f.stat().st_mode) == 0o600
    secrets.set_secret("openai_key", None)
    assert secrets.get_secret("openai_key") is None


def test_secret_uses_keyring_when_available(monkeypatch, tmp_path):
    store = {}
    monkeypatch.setattr(secrets.keyring, "get_password", lambda s, n: store.get((s, n)))
    monkeypatch.setattr(secrets.keyring, "set_password", lambda s, n, v: store.__setitem__((s, n), v))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    secrets.set_secret("google_token", "tok")
    assert store[("agendapop", "google_token")] == "tok"
    assert secrets.get_secret("google_token") == "tok"
    assert not (tmp_path / "agendapop" / "secrets.json").exists()
