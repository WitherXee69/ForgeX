"""Frameless title bar with pill window controls and system move support."""
from __future__ import annotations

from PySide6.QtCore import QPoint, QSize, Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QWidget

from ..theme import tokens as tk
from . import icons
from .controls import PressButton
from .surface import IconBadge


class TitleBar(QWidget):
    """Top chrome: brand mark, mono build label, min / max / close pills."""

    def __init__(self, window: QWidget) -> None:
        super().__init__(window)
        self.window = window
        self._drag_pos = QPoint()
        self.setObjectName("TitleBar")
        self.setFixedHeight(46)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 0, 14, 0)
        layout.setSpacing(10)

        mark = IconBadge("sparkle", "grad", 22, 7)
        layout.addWidget(mark)
        self.title = QLabel("FORGEX  ·  V1.0.0  ·  CYBER SAKURA")
        self.title.setObjectName("WindowTitle")
        layout.addWidget(self.title)
        layout.addStretch(1)

        self.max_button: PressButton | None = None
        controls = (
            ("minus", "MinButton", self.window.showMinimized, 16),
            ("square", "MaxButton", self.toggle_maximize, 13),
            ("x", "CloseButton", self.window.close, 15),
        )
        for icon_name, name, callback, glyph in controls:
            hover = tk.DANGER_SOFT if name == "CloseButton" else tk.INK
            button = PressButton(
                "",
                self,
                object_name=name,
                icon=icons.make_icon(icon_name, tk.MUTE, glyph, hover_color=hover),
                icon_size=glyph,
                min_height=0,
            )
            button.setFixedSize(34, 28)
            button.setIconSize(QSize(glyph, glyph))
            button.clicked.connect(callback)
            layout.addWidget(button)
            if name == "MaxButton":
                self.max_button = button

        # Clicks on inert labels should still drag the window.
        for inert in (mark, self.title):
            inert.setAttribute(Qt.WA_TransparentForMouseEvents, True)

    def toggle_maximize(self) -> None:
        if self.window.isMaximized():
            self.window.showNormal()
            self._set_maximize_icon(False)
        else:
            self.window.showMaximized()
            self._set_maximize_icon(True)

    def _set_maximize_icon(self, maximized: bool) -> None:
        if self.max_button is None:
            return
        icon_name = "restore" if maximized else "square"
        self.max_button.setIcon(icons.make_icon(icon_name, tk.MUTE, 13, hover_color=tk.INK))

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() != Qt.LeftButton:
            return
        handle = self.window.windowHandle()
        if handle is not None and handle.startSystemMove():
            event.accept()
            return
        self._drag_pos = event.globalPosition().toPoint() - self.window.frameGeometry().topLeft()
        event.accept()

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        if event.buttons() & Qt.LeftButton and not self.window.isMaximized():
            self.window.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def mouseDoubleClickEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.LeftButton:
            self.toggle_maximize()
            event.accept()
