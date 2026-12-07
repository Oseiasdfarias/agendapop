from __future__ import annotations

import os
from pathlib import Path

APP = "agendapop"


def _xdg(var: str, default: str) -> Path:
    base = Path(os.environ.get(var) or Path.home() / default)
    path = base / APP
    path.mkdir(parents=True, exist_ok=True)
    return path


def config_dir() -> Path:
    return _xdg("XDG_CONFIG_HOME", ".config")


def state_dir() -> Path:
    return _xdg("XDG_STATE_HOME", ".local/state")


def cache_dir() -> Path:
    return _xdg("XDG_CACHE_HOME", ".cache")
