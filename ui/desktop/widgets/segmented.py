"""Segmented pill control (theme nav: segmented) for repository tabs."""
from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtGui import QFont, QFontMetrics
from PySide6.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QWidget

from .controls import PressButton
from .surface import set_tracking


class SegmentedControl(QFrame):
    """Exclusive pill buttons; emits ``changed(index)`` on user picks."""

    changed = Signal(int)

    def __init__(self, labels: list[str], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("Segmented")
        row = QHBoxLayout(self)
        row.setContentsMargins(3, 3, 3, 3)
        row.setSpacing(2)
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self._buttons: list[PressButton] = []
        self._labels: list[str] = []
        for index, label in enumerate(labels):
            # 44 px tall = 2 x --tp-r-seg (22), so the active pill stays round.
            text = label.upper()
            button = PressButton(text, self, object_name="Segment", min_height=44)
            button.setCheckable(True)
            set_tracking(button, 1.0)
            self._group.addButton(button, index)
            button.clicked.connect(
                lambda checked=False, picked=index: self.changed.emit(picked)
            )
            row.addWidget(button)
            self._buttons.append(button)
            self._labels.append(text)
        self.setFixedHeight(50)
        if self._buttons:
            self._buttons[0].setChecked(True)

    def showEvent(self, event) -> None:  # noqa: N802
        super().showEvent(event)
        self._reserve_bold_width()

    def _reserve_bold_width(self) -> None:
        """Size every pill for its checked (bold) label.

        QSS paints ``:checked`` text in bold, but the pill is laid out from
        the regular-weight size hint (content == regular text width). On
        hinted/scaled displays bold glyphs come out a pixel or two wider, so
        the first and last letters get clipped. Reserve the bold advance plus
        a small cushion up front.
        """
        for label, button in zip(self._labels, self._buttons):
            button.ensurePolished()
            regular = button.font()
            bold = QFont(regular)
            bold.setBold(True)
            regular_w = QFontMetrics(regular).horizontalAdvance(label)
            bold_w = QFontMetrics(bold).horizontalAdvance(label)
            chrome = button.sizeHint().width() - regular_w   # padding + border
            if chrome > 0:
                button.setMinimumWidth(bold_w + chrome + 4)

    def set_current(self, index: int) -> None:
        if 0 <= index < len(self._buttons):
            self._buttons[index].setChecked(True)

    def current_index(self) -> int:
        for index, button in enumerate(self._buttons):
            if button.isChecked():
                return index
        return 0
