"""Motion helpers — the theme's reveal (tp-blur-in → fade), stagger and spinner."""
from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, QRectF, Qt, QTimer
from PySide6.QtGui import QPainter, QPen
from PySide6.QtWidgets import QGraphicsOpacityEffect, QWidget

from ..theme import tokens as tk

EASE = QEasingCurve(QEasingCurve.OutCubic)
_MAX_STAGGER = 6


def _has_effect_descendant(widget: QWidget) -> bool:
    return any(child.graphicsEffect() is not None for child in widget.findChildren(QWidget))


def reveal(widget: QWidget | None, delay_ms: int = 0, duration: int | None = None):
    """Fade a widget in once. Skipped when the slot or a child carries an effect."""
    if widget is None or widget.graphicsEffect() is not None:
        return None
    if _has_effect_descendant(widget):
        return None
    effect = QGraphicsOpacityEffect(widget)
    effect.setOpacity(0.0)
    widget.setGraphicsEffect(effect)
    animation = QPropertyAnimation(effect, b"opacity", widget)
    animation.setDuration(int(duration or tk.DUR_SLOW))
    animation.setStartValue(0.0)
    animation.setEndValue(1.0)
    animation.setEasingCurve(EASE)

    def _finish() -> None:
        if widget.graphicsEffect() is effect:
            widget.setGraphicsEffect(None)

    def _start() -> None:
        widget._reveal_animation = animation
        animation.start()

    animation.finished.connect(_finish)
    timer = QTimer(widget)
    timer.setSingleShot(True)
    timer.timeout.connect(_start)
    timer.start(max(0, int(delay_ms)))
    return animation


def stagger(widgets, base_delay: int = 0, duration: int | None = None) -> None:
    """Reveal a list of widgets with the theme's --tp-stagger (capped at 6)."""
    for index, widget in enumerate(widgets):
        reveal(widget, base_delay + min(index, _MAX_STAGGER) * tk.STAGGER, duration)


class Spinner(QWidget):
    """Rotating arc used for the loading state (tp-spin)."""

    def __init__(self, parent: QWidget | None = None, size: int = 34) -> None:
        super().__init__(parent)
        self.setFixedSize(size, size)
        self._angle = 0
        self._timer = QTimer(self)
        self._timer.setInterval(16)
        self._timer.timeout.connect(self._step)

    def _step(self) -> None:
        self._angle = (self._angle + 7) % 360
        self.update()

    def showEvent(self, event) -> None:  # noqa: N802
        super().showEvent(event)
        self._timer.start()

    def hideEvent(self, event) -> None:  # noqa: N802
        super().hideEvent(event)
        self._timer.stop()

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(self.rect()).adjusted(4, 4, -4, -4)
        pen = QPen(tk.color(tk.LINE, 120), 3)
        pen.setCapStyle(Qt.RoundCap)
        painter.setPen(pen)
        painter.drawEllipse(rect)
        pen.setColor(tk.color(tk.ACC))
        painter.setPen(pen)
        painter.drawArc(rect, int(-self._angle * 16), int(280 * 16))
        painter.end()
