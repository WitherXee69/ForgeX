"""Ghost result rows with a sweeping shimmer for the Discover loading state."""
from __future__ import annotations

from PySide6.QtCore import QRectF, Qt, QTimer
from PySide6.QtGui import QLinearGradient, QPainter
from PySide6.QtWidgets import QSizePolicy, QWidget

from ..theme import tokens as tk


class SkeletonRows(QWidget):
    """Animated placeholder rows shaped like the repository result rows."""

    _ROW_HEIGHT = 78
    _ROW_GAP = 10
    _SWEEP_STEP = 0.018

    def __init__(self, rows: int = 5, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._rows = max(1, rows)
        self._phase = 0.0
        self._timer = QTimer(self)
        self._timer.setInterval(tk.FX_INTERVAL_MS)
        self._timer.timeout.connect(self._advance)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    # ── animation ──────────────────────────────────────────────────────────
    def showEvent(self, event) -> None:  # noqa: N802
        super().showEvent(event)
        self._timer.start()

    def hideEvent(self, event) -> None:  # noqa: N802
        super().hideEvent(event)
        self._timer.stop()

    def _advance(self) -> None:
        self._phase = (self._phase + self._SWEEP_STEP) % 1.0
        self.update()

    # ── painting ───────────────────────────────────────────────────────────
    def _sweep(self, width: float) -> QLinearGradient:
        gradient = QLinearGradient(0.0, 0.0, width, 0.0)
        base = tk.color(tk.PINK, 30)
        lift = tk.color(tk.PINK, 96)
        peak = min(1.0, max(0.0, self._phase))
        left = max(0.0, peak - 0.18)
        right = min(1.0, peak + 0.18)
        gradient.setColorAt(0.0, base)
        if left > 0.0:
            gradient.setColorAt(left, base)
        gradient.setColorAt(peak, lift)
        if right < 1.0:
            gradient.setColorAt(right, base)
        gradient.setColorAt(1.0, base)
        return gradient

    def paintEvent(self, event) -> None:  # noqa: N802
        width = float(self.width())
        if width <= 0.0:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setPen(Qt.NoPen)
        sweep = self._sweep(width)

        top = 0.0
        for index in range(self._rows):
            if top + self._ROW_HEIGHT > self.height() + self._ROW_HEIGHT:
                break
            self._paint_row(painter, top, width, sweep)
            top += self._ROW_HEIGHT + self._ROW_GAP
        painter.end()

    def _paint_row(self, painter: QPainter, top: float, width: float, sweep: QLinearGradient) -> None:
        painter.setBrush(sweep)
        # monogram tile
        painter.drawRoundedRect(QRectF(12.0, top + 16.0, 44.0, 44.0), 12.0, 12.0)
        # title, description and meta bars
        title_width = min(220.0, width * 0.38)
        desc_width = min(420.0, width * 0.70)
        painter.drawRoundedRect(QRectF(72.0, top + 18.0, title_width, 15.0), 7.0, 7.0)
        painter.drawRoundedRect(QRectF(72.0, top + 40.0, desc_width, 10.0), 5.0, 5.0)
        meta_x = 72.0
        for meta_width in (44.0, 44.0, 60.0):
            painter.drawRoundedRect(QRectF(meta_x, top + 58.0, meta_width, 9.0), 4.5, 4.5)
            meta_x += meta_width + 12.0
