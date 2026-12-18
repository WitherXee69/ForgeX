"""Ambient FX layer — drifting sakura petals + lantern bokeh (.tp-fx)."""
from __future__ import annotations

import math
import random

from PySide6.QtCore import QEvent, QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QPainter, QPainterPath, QRadialGradient, QRegion
from PySide6.QtWidgets import QWidget

from ..theme import tokens as tk
from .petals import petal_path

_PETAL_COLORS = (tk.ACC, tk.ACC, tk.ACC, tk.INK, tk.ACC_2)


class SakuraFx(QWidget):
    """Petals over neon. Parent-sized, click-through, bottom of the z-stack."""

    def __init__(
        self,
        parent: QWidget,
        petals: int = 18,
        bokeh: int = 5,
        clip_radius: int = 0,
        seed: int = 7,
    ) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WA_NoSystemBackground, True)
        self.setObjectName("SakuraFx")
        self._rng = random.Random(seed)
        self._petals = [self._spawn(initial=True) for _ in range(petals)]
        self._bokeh_items = [self._spawn_bokeh() for _ in range(bokeh)]
        self._clip_radius = clip_radius
        self._elapsed = 0.0
        self._timer = QTimer(self)
        self._timer.setInterval(tk.FX_INTERVAL_MS)
        self._timer.timeout.connect(self._step)
        parent.installEventFilter(self)
        self.setGeometry(parent.rect())
        self.lower()

    # ── lifecycle ──────────────────────────────────────────────────────────
    def showEvent(self, event) -> None:  # noqa: N802
        super().showEvent(event)
        self._timer.start()

    def hideEvent(self, event) -> None:  # noqa: N802
        super().hideEvent(event)
        self._timer.stop()

    def eventFilter(self, watched, event) -> bool:  # noqa: N802
        if watched is self.parent() and event.type() == QEvent.Resize:
            self.setGeometry(watched.rect())
            self._apply_mask()
        return super().eventFilter(watched, event)

    def _apply_mask(self) -> None:
        if self._clip_radius > 0:
            path = QPainterPath()
            path.addRoundedRect(QRectF(self.rect()), self._clip_radius, self._clip_radius)
            self.setMask(QRegion(path.toFillPolygon().toPolygon()))
        else:
            self.clearMask()

    # ── particle state ─────────────────────────────────────────────────────
    def _spawn(self, initial: bool = False) -> dict:
        rng = self._rng
        return {
            "x": rng.uniform(0.02, 0.98),
            "y": rng.uniform(0.05, 1.05) if initial else rng.uniform(-0.12, -0.03),
            "size": rng.uniform(4.0, 9.5),
            "speed": rng.uniform(0.035, 0.085),
            "drift": rng.uniform(10.0, 34.0),
            "freq": rng.uniform(0.35, 0.9),
            "phase": rng.uniform(0.0, math.tau),
            "angle": rng.uniform(0.0, 360.0),
            "spin": rng.uniform(-45.0, 45.0),
            "alpha": rng.randint(92, 190),
            "color": rng.choice(_PETAL_COLORS),
        }

    def _spawn_bokeh(self) -> dict:
        rng = self._rng
        return {
            "x": rng.uniform(0.05, 0.95),
            "y": rng.uniform(0.05, 0.95),
            "radius": rng.uniform(46.0, 130.0),
            "alpha": rng.randint(14, 30),
            "phase": rng.uniform(0.0, math.tau),
            "speed": rng.uniform(0.12, 0.3),
            "color": rng.choice((tk.ACC_2, tk.ACC)),
        }

    def _step(self) -> None:
        dt = self._timer.interval() / 1000.0
        self._elapsed += dt
        for particle in self._petals:
            particle["y"] += particle["speed"] * dt
            particle["angle"] += particle["spin"] * dt
            if particle["y"] > 1.12:
                particle.update(self._spawn(initial=False))
        self.update()

    # ── painting ───────────────────────────────────────────────────────────
    def paintEvent(self, event) -> None:  # noqa: N802
        width, height = self.width(), self.height()
        if width <= 0 or height <= 0:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        self._paint_bokeh(painter, width, height)
        self._paint_petals(painter, width, height)
        painter.end()

    def _paint_bokeh(self, painter: QPainter, width: int, height: int) -> None:
        painter.setPen(Qt.NoPen)
        for item in self._bokeh_items:
            cx = item["x"] * width + math.sin(self._elapsed * item["speed"] + item["phase"]) * 26.0
            cy = item["y"] * height + math.cos(self._elapsed * item["speed"] * 0.8 + item["phase"]) * 18.0
            gradient = QRadialGradient(cx, cy, item["radius"])
            gradient.setColorAt(0.0, tk.color(item["color"], item["alpha"]))
            gradient.setColorAt(0.62, tk.color(item["color"], int(item["alpha"] * 0.35)))
            gradient.setColorAt(1.0, tk.color(item["color"], 0))
            painter.setBrush(gradient)
            painter.drawEllipse(QPointF(cx, cy), item["radius"], item["radius"])

    def _paint_petals(self, painter: QPainter, width: int, height: int) -> None:
        painter.setPen(Qt.NoPen)
        for particle in self._petals:
            x = particle["x"] * width + math.sin(
                self._elapsed * particle["freq"] * math.tau + particle["phase"]
            ) * particle["drift"]
            painter.save()
            painter.translate(x, particle["y"] * height)
            painter.rotate(particle["angle"])
            painter.setBrush(tk.color(particle["color"], particle["alpha"]))
            painter.drawPath(petal_path(particle["size"]))
            painter.restore()
