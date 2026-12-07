"""Aviso rápido no canto da tela (confirmação de conexão, erros)."""
from __future__ import annotations

import sys

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QGuiApplication, QPainter
from PySide6.QtWidgets import QLabel, QStyle, QStyleOption, QVBoxLayout, QWidget

WIDTH = 380
MARGIN = 12


class Toast(QWidget):
    def __init__(self, title: str, detail: str, ok: bool, corner: str = "top-right", seconds: int = 10):
        flags = Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
        if sys.platform.startswith("linux") and QGuiApplication.platformName() == "xcb":
            flags |= Qt.X11BypassWindowManagerHint
        super().__init__(None, flags)
        self.setObjectName("Toast")
        self.setProperty("state", "ok" if ok else "err")
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_StyledBackground)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setFixedWidth(WIDTH)
        t = QLabel(title, self, objectName="toastTitle")
        d = QLabel(detail, self, objectName="toastDetail")
        d.setWordWrap(True)
        hint = QLabel("clique para fechar", self, objectName="toastHint")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(4)
        lay.addWidget(t)
        lay.addWidget(d)
        lay.addWidget(hint)
        self.adjustSize()
        screen = QGuiApplication.primaryScreen()
        if screen is not None:
            a = screen.availableGeometry()
            x = a.right() - MARGIN - WIDTH if "right" in corner else a.left() + MARGIN
            y = a.top() + MARGIN if "top" in corner else a.bottom() - MARGIN - self.height()
            self.move(x, y)
        QTimer.singleShot(seconds * 1000, self.close)

    def mousePressEvent(self, _e):  # noqa: N802
        self.close()

    def paintEvent(self, _e):  # noqa: N802
        opt = QStyleOption()
        opt.initFrom(self)
        self.style().drawPrimitive(QStyle.PE_Widget, opt, QPainter(self), self)
