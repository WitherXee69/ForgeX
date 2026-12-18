"""Pill search bar with focus glow (shared by Home and Discover)."""
from __future__ import annotations

from PySide6.QtCore import QEvent, Qt, Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QLineEdit, QWidget

from ..theme import tokens as tk
from . import icons
from .controls import PressButton
from .surface import style_placeholder


class SearchBar(QFrame):
    """Pill input + primary CTA; emits ``submitted`` with the trimmed query."""

    submitted = Signal(str)

    def __init__(
        self,
        placeholder: str = "Search repositories…",
        button_text: str = "Search",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("SearchBar")
        self.setProperty("focused", False)
        row = QHBoxLayout(self)
        row.setContentsMargins(16, 8, 8, 8)
        row.setSpacing(10)

        lead = QLabel()
        lead.setFixedSize(18, 18)
        lead.setPixmap(icons.make_pixmap("search", tk.ACC, 18))
        row.addWidget(lead)

        self.input = QLineEdit()
        self.input.setObjectName("SearchInput")
        self.input.setPlaceholderText(placeholder)
        self.input.setClearButtonEnabled(False)
        style_placeholder(self.input)
        self.input.returnPressed.connect(self._submit)
        self.input.installEventFilter(self)
        row.addWidget(self.input, 1)

        self.clear_button = PressButton(
            "",
            self,
            object_name="IconButton",
            icon=icons.make_icon("x", tk.MUTE, 16, hover_color=tk.ACC),
            icon_size=16,
            min_height=32,
            min_width=32,
        )
        self.clear_button.setFixedSize(32, 32)
        self.clear_button.setToolTip("Clear search")
        self.clear_button.setVisible(False)
        self.clear_button.clicked.connect(self._clear)
        row.addWidget(self.clear_button)
        self.input.textChanged.connect(self._sync_clear_visible)

        # 48 px = pill radius 2x: Qt drops the radius when it exceeds half
        # the control height (bar interior is 64 - 8 - 8 = 48).
        self.button = PressButton(
            button_text,
            self,
            object_name="PrimaryButton",
            icon=icons.make_icon("arrow-right", tk.ACC_INK, 18),
            min_height=48,
        )
        self.button.clicked.connect(self._submit)
        row.addWidget(self.button)
        self.setMinimumHeight(64)

    def eventFilter(self, watched, event) -> bool:  # noqa: N802
        if watched is self.input:
            if event.type() == QEvent.FocusIn:
                self._set_focused(True)
            elif event.type() == QEvent.FocusOut:
                self._set_focused(False)
            elif event.type() == QEvent.KeyPress and event.key() == Qt.Key_Escape:
                if self.input.text():
                    self._clear()
                else:
                    self.input.clearFocus()
                return True
        return super().eventFilter(watched, event)

    def _sync_clear_visible(self, text: str) -> None:
        self.clear_button.setVisible(bool(text))

    def _clear(self) -> None:
        self.input.clear()
        self.input.setFocus()

    def _set_focused(self, focused: bool) -> None:
        self.setProperty("focused", focused)
        self.style().unpolish(self)
        self.style().polish(self)

    def _submit(self) -> None:
        query = self.input.text().strip()
        if query:
            self.submitted.emit(query)

    def text(self) -> str:
        return self.input.text().strip()

    def setText(self, text: str) -> None:  # noqa: N802
        self.input.setText(text or "")

    def setFocus(self) -> None:  # noqa: N802
        self.input.setFocus()
