from __future__ import annotations

import sys
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path

import tomli_w

from . import paths

if sys.version_info >= (3, 11):
    import tomllib
else:  # pragma: no cover
    import tomli as tomllib


def _norm_offsets(values) -> list[int]:
    return sorted({int(v) for v in values if int(v) >= 0}, reverse=True)


@dataclass
class Config:
    source: str = "google"  # "google" | "ical"
    client_secret_path: str = ""
    calendars: list[str] = field(default_factory=lambda: ["primary"])
    ical_urls: list[str] = field(default_factory=list)
    offsets_min: list[int] = field(default_factory=lambda: [10, 1, 0])
    snooze_min: int = 5
    sync_min: int = 5
    notify_all_day: bool = False
    sound: bool = True
    corner: str = "top-right"
    theme: str = "macglass"
    ai_enabled: bool = False
    ai_model: str = "gpt-4o-mini"
    autostart: bool = False

    def __post_init__(self) -> None:
        self.offsets_min = _norm_offsets(self.offsets_min)

    @staticmethod
    def default_path() -> Path:
        return paths.config_dir() / "config.toml"

    @classmethod
    def load(cls, path: Path | None = None) -> "Config":
        path = path or cls.default_path()
        if not path.exists():
            return cls()
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        known = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in data.items() if k in known})

    def save(self, path: Path | None = None) -> None:
        path = path or self.default_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(tomli_w.dumps(asdict(self)), encoding="utf-8")
        tmp.replace(path)
