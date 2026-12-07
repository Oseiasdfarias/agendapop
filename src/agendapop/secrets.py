"""Segredos no keyring do sistema; arquivo 0600 como alternativa."""
from __future__ import annotations

import json
import os
from pathlib import Path

import keyring
import keyring.errors

from . import paths

SERVICE = "agendapop"


def _file() -> Path:
    return paths.config_dir() / "secrets.json"


def _read_file() -> dict:
    try:
        return json.loads(_file().read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        return {}


def _write_file(data: dict) -> None:
    f = _file()
    fd = os.open(f, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(data, fh)
    os.chmod(f, 0o600)


def get_secret(name: str) -> str | None:
    try:
        value = keyring.get_password(SERVICE, name)
        if value is not None:
            return value
    except keyring.errors.KeyringError:
        pass
    except Exception:  # backends exóticos
        pass
    return _read_file().get(name)


def set_secret(name: str, value: str | None) -> None:
    try:
        if value is None:
            try:
                keyring.delete_password(SERVICE, name)
            except keyring.errors.PasswordDeleteError:
                pass
        else:
            keyring.set_password(SERVICE, name, value)
        stored_in_keyring = True
    except Exception:
        stored_in_keyring = False
    data = _read_file()
    if stored_in_keyring:
        if name in data:
            data.pop(name)
            _write_file(data)
        return
    if value is None:
        data.pop(name, None)
    else:
        data[name] = value
    _write_file(data)
