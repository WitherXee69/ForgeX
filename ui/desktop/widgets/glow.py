"""Neon glow helper — the theme's --tp-sh as a QGraphicsDropShadowEffect."""
from __future__ import annotations

from PySide6.QtWidgets import QGraphicsDropShadowEffect, QWidget

from ..theme import tokens as tk


def apply_glow(
    widget: QWidget,
    hex_color: str = tk.ACC,
    blur: int = 28,
    alpha: int = 150,
    offset: tuple[int, int] = (0, 0),
) -> QGraphicsDropShadowEffect:
    effect = QGraphicsDropShadowEffect(widget)
    effect.setColor(tk.color(hex_color, alpha))
    effect.setBlurRadius(blur)
    effect.setOffset(offset[0], offset[1])
    widget.setGraphicsEffect(effect)
    widget._glow = effect  # keep the Python wrapper alive alongside its parent
    return effect
