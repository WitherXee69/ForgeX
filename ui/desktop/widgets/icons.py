"""Line-icon factory: inline SVG → crisp QPixmap / QIcon / gradient badge."""
from __future__ import annotations

from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtGui import QIcon, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtSvg import QSvgRenderer

from ..theme import tokens as tk

_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
    'stroke="{color}" stroke-width="{stroke}" stroke-linecap="round" '
    'stroke-linejoin="round">{body}</svg>'
)

_ICONS: dict[str, str] = {
    "home": '<path d="M3.5 10.5 12 3.5l8.5 7"/><path d="M6 9.5V20h12V9.5"/><path d="M10 20v-5.5h4V20"/>',
    "compass": '<circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2 5-5 2 2-5z"/>',
    "layers": '<path d="m12 3 9 5-9 5-9-5 9-5z"/><path d="m3 12 9 5 9-5"/><path d="m3 16 9 5 9-5"/>',
    "sliders": (
        '<path d="M4 6h7M16 6h4"/><circle cx="13.5" cy="6" r="2.3"/>'
        '<path d="M4 12h2M11 12h9"/><circle cx="8.5" cy="12" r="2.3"/>'
        '<path d="M4 18h10M19 18h1"/><circle cx="16.5" cy="18" r="2.3"/>'
    ),
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5"/><path d="M12 7.5h.01"/>',
    "sparkle": (
        '<path d="M12 3c.7 4.5 2.8 6.6 7.5 7.5-4.7.9-6.8 3-7.5 7.5-.7-4.5-2.8-6.6-7.5-7.5'
        'C9.2 9.6 11.3 7.5 12 3z"/>'
        '<path d="M19 16.5c.3 1.6 1 2.3 2.5 2.5-1.5.3-2.2 1-2.5 2.5-.3-1.5-1-2.2-2.5-2.5 '
        '1.5-.2 2.2-.9 2.5-2.5z"/>'
    ),
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="m20 20-3.8-3.8"/>',
    "arrow-right": '<path d="M4 12h15"/><path d="m13 6 6 6-6 6"/>',
    "arrow-left": '<path d="M20 12H5"/><path d="m11 6-6 6 6 6"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4.5 20c1.2-3.7 4-5.5 7.5-5.5s6.3 1.8 7.5 5.5"/>',
    "lock": '<rect x="5" y="10.5" width="14" height="10" rx="2.5"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5"/>',
    "eye": '<path d="M2.5 12S6 6 12 6s9.5 6 9.5 6-3.5 6-9.5 6-9.5-6-9.5-6z"/><circle cx="12" cy="12" r="2.6"/>',
    "eye-off": (
        '<path d="M4 4l16 16"/><path d="M9.5 6.4A9.4 9.4 0 0 1 12 6c6 0 9.5 6 9.5 6'
        'a16 16 0 0 1-3 3.5"/><path d="M6.2 8.3C4 9.8 2.5 12 2.5 12S6 18 12 18c1.2 0 2.3-.2 3.3-.6"/>'
        '<path d="M9.9 9.9a3 3 0 0 0 4.2 4.2"/>'
    ),
    "star": '<path d="m12 3.5 2.6 5.4 5.9.8-4.3 4.1 1 5.9-5.2-2.8-5.2 2.8 1-5.9L3.5 9.7l5.9-.8z"/>',
    "fork": (
        '<circle cx="6" cy="5" r="2"/><circle cx="18" cy="5" r="2"/><circle cx="12" cy="19" r="2"/>'
        '<path d="M6 7v2a3 3 0 0 0 3 3h6a3 3 0 0 0 3-3V7"/><path d="M12 12v5"/>'
    ),
    "shield": '<path d="M12 3 5 6v5c0 4.4 3 8 7 10 4-2 7-5.6 7-10V6z"/><path d="m9 12 2 2 4-4"/>',
    "code": '<path d="m9 7-5 5 5 5"/><path d="m15 7 5 5-5 5"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7.5V12l3 2"/>',
    "bolt": '<path d="M13 3 5 13.5h6L10 21l8-10.5h-6z"/>',
    "download": '<path d="M12 4v11"/><path d="m7.5 11 4.5 4.5 4.5-4.5"/><path d="M5 19h14"/>',
    "play": '<path d="m8 5 11 7-11 7z"/>',
    "x": '<path d="m6 6 12 12M18 6 6 18"/>',
    "minus": '<path d="M6 12h12"/>',
    "square": '<rect x="5.5" y="5.5" width="13" height="13" rx="2.5"/>',
    "restore": '<rect x="4.5" y="7.5" width="12" height="12" rx="2.5"/><path d="M8 7.5V5.5h11v11h-2"/>',
    "folder": '<path d="M3.5 6.5h6l2 2.5h9V19h-17z"/>',
    "tag": '<path d="m3 11.5 8.5 8.5 9-9V3h-8z"/><circle cx="16.5" cy="7.5" r="1.3"/>',
    "package": '<path d="m12 3 8 4.5v9L12 21l-8-4.5v-9z"/><path d="M4 7.5 12 12l8-4.5"/><path d="M12 12v9"/>',
    "book": (
        '<path d="M4 5.5C6.5 4.5 9 4.5 12 6c3-1.5 5.5-1.5 8-.5v13c-2.5-1-5-1-8 .5-3-1.5-5.5-1.5-8-.5z"/>'
        '<path d="M12 6v13"/>'
    ),
    "list": (
        '<path d="M8 6.5h12M8 12h12M8 17.5h12"/><circle cx="4" cy="6.5" r="1"/>'
        '<circle cx="4" cy="12" r="1"/><circle cx="4" cy="17.5" r="1"/>'
    ),
    "terminal": '<rect x="3" y="4" width="18" height="16" rx="2.5"/><path d="m7 9.5 3 2.5-3 2.5"/><path d="M12.5 15H17"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
    "refresh": (
        '<path d="M20 12a8 8 0 0 1-13.7 5.6"/><path d="M4 12a8 8 0 0 1 13.7-5.6"/>'
        '<path d="M18 3v4h-4"/><path d="M6 21v-4h4"/>'
    ),
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3c2.6 3 2.6 15 0 18-2.6-3-2.6-15 0-18z"/>',
}

_TONES: dict[str, tuple[str | None, int, str, int, str]] = {
    # tone: (fill hex, fill alpha, border hex, border alpha, glyph hex)
    "pink": (tk.PINK, 30, tk.LINE, 150, tk.ACC),
    "aqua": (tk.ACC_2, 34, tk.ACC_2, 110, tk.ACC_2),
    "ink": (tk.PINK, 16, tk.LINE, 90, tk.INK),
    "grad": (None, 0, tk.ACC_2, 140, tk.ACC_INK),
}


def _render(painter: QPainter, name: str, color: str, rect: QRectF, stroke: float = 1.8) -> None:
    body = _ICONS.get(name)
    if body is None:
        return
    svg = _SVG.format(color=color, stroke=stroke, body=body)
    QSvgRenderer(QByteArray(svg.encode("utf-8"))).render(painter, rect)


def make_pixmap(name: str, color: str = tk.INK, size: int = 20, stroke: float = 1.8) -> QPixmap:
    ratio = 2
    pixmap = QPixmap(size * ratio, size * ratio)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    _render(painter, name, color, QRectF(0, 0, size * ratio, size * ratio), stroke)
    painter.end()
    pixmap.setDevicePixelRatio(ratio)
    return pixmap


def make_icon(
    name: str,
    color: str = tk.INK,
    size: int = 20,
    *,
    hover_color: str | None = None,
    selected_color: str | None = None,
    on_color: str | None = None,
) -> QIcon:
    icon = QIcon()
    icon.addPixmap(make_pixmap(name, color, size), QIcon.Normal, QIcon.Off)
    icon.addPixmap(make_pixmap(name, hover_color or tk.ACC, size), QIcon.Active, QIcon.Off)
    if on_color:
        icon.addPixmap(make_pixmap(name, on_color, size), QIcon.Normal, QIcon.On)
        icon.addPixmap(make_pixmap(name, on_color, size), QIcon.Active, QIcon.On)
    if selected_color:
        icon.addPixmap(make_pixmap(name, selected_color, size), QIcon.Selected, QIcon.Off)
        icon.addPixmap(make_pixmap(name, selected_color, size), QIcon.Selected, QIcon.On)
    return icon


def make_badge(name: str, tone: str = "pink", size: int = 40, radius: int = 12, icon_size: int | None = None) -> QPixmap:
    """Rounded icon tile used in nav, tiles, list rows and empty states."""
    ratio = 2
    pixel = size * ratio
    fill_hex, fill_alpha, border_hex, border_alpha, glyph = _TONES.get(tone, _TONES["pink"])
    pixmap = QPixmap(pixel, pixel)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    edge = 0.75 * ratio
    path = QPainterPath()
    path.addRoundedRect(
        QRectF(edge, edge, pixel - 2 * edge, pixel - 2 * edge),
        max(1.0, radius * ratio - edge),
        max(1.0, radius * ratio - edge),
    )
    if fill_hex is None:
        gradient = QLinearGradient(0, 0, pixel, pixel)
        gradient.setColorAt(0.0, tk.color(tk.ACC))
        gradient.setColorAt(1.0, tk.color(tk.ACC_2))
        painter.fillPath(path, gradient)
    else:
        painter.fillPath(path, tk.color(fill_hex, fill_alpha))
    painter.setPen(QPen(tk.color(border_hex, border_alpha), tk.BW * ratio))
    painter.setBrush(Qt.NoBrush)
    painter.drawPath(path)
    glyph_px = (icon_size or int(size * 0.5)) * ratio
    offset = (pixel - glyph_px) / 2
    _render(painter, name, glyph, QRectF(offset, offset, glyph_px, glyph_px))
    painter.end()
    pixmap.setDevicePixelRatio(ratio)
    return pixmap
