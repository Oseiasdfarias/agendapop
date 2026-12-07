from __future__ import annotations

from importlib import resources

THEMES = {"macglass": "MacGlass (escuro, pixel)", "light": "Claro"}


def stylesheet(name: str) -> str:
    name = name if name in THEMES else "macglass"
    return resources.files("agendapop.ui").joinpath("themes", f"{name}.qss").read_text(encoding="utf-8")
