"""Sakura petal geometry shared by the FX layer and the gradient covers."""
from __future__ import annotations

from PySide6.QtGui import QPainterPath

_PATH_CACHE: dict[float, QPainterPath] = {}


def petal_path(size: float) -> QPainterPath:
    """Notched sakura petal centred on the origin, roughly 2 * size tall."""
    key = round(max(0.5, size), 1)
    cached = _PATH_CACHE.get(key)
    if cached is not None:
        return cached
    s = key
    path = QPainterPath()
    path.moveTo(-0.34 * s, -0.92 * s)
    path.cubicTo(-1.05 * s, -0.35 * s, -0.85 * s, 0.70 * s, 0.0, s)
    path.cubicTo(0.85 * s, 0.70 * s, 1.05 * s, -0.35 * s, 0.34 * s, -0.92 * s)
    path.cubicTo(0.20 * s, -0.78 * s, 0.12 * s, -0.74 * s, 0.0, -0.66 * s)
    path.cubicTo(-0.12 * s, -0.74 * s, -0.20 * s, -0.78 * s, -0.34 * s, -0.92 * s)
    path.closeSubpath()
    _PATH_CACHE[key] = path
    return path
