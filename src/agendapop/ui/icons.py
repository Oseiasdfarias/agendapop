"""Ícone do app desenhado em pixels (calendário 12×12), sem arquivos externos."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap

GRID = [
    "..#......#..",
    "############",
    "#..........#",
    "############",
    "#..........#",
    "#.##.##.##.#",
    "#..........#",
    "#.##.##.##.#",
    "#..........#",
    "#.##.##....#",
    "#..........#",
    "############",
]


def app_icon(color: str = "#dfdfdf", alert: bool = False) -> QIcon:
    icon = QIcon()
    for scale in (2, 3, 4):
        px = QPixmap(12 * scale, 12 * scale)
        px.fill(Qt.transparent)
        p = QPainter(px)
        p.setPen(Qt.NoPen)
        for y, row in enumerate(GRID):
            for x, ch in enumerate(row):
                if ch == "#":
                    c = QColor("#fabd2f" if alert and y in (1, 3) else color)
                    p.fillRect(x * scale, y * scale, scale, scale, c)
        p.end()
        icon.addPixmap(px)
    return icon
