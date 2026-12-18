"""Surfaces, typography primitives and small display widgets for CYBER SAKURA."""
from __future__ import annotations

from PySide6.QtCore import QEvent, QRectF, Qt
from PySide6.QtGui import (
    QFont,
    QFontMetrics,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPalette,
    QPen,
    QRadialGradient,
)
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from ..theme import tokens as tk
from . import icons
from .petals import petal_path


class AppSurface(QFrame):
    """Root canvas — paints --tp-canvas (radial bloom over the plum base)."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("AppRoot")
        self._radius = tk.R_LG

    def set_corner_radius(self, radius: int) -> None:
        if radius != self._radius:
            self._radius = radius
            self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(self.rect())
        path = QPainterPath()
        path.addRoundedRect(rect.adjusted(0.75, 0.75, -0.75, -0.75), self._radius, self._radius)
        painter.setClipPath(path)
        painter.fillRect(rect, tk.color(tk.BG))

        reach = max(rect.width(), rect.height())
        bloom = QRadialGradient(rect.width() * 0.70, rect.height() * 0.06, reach * 0.66)
        bloom.setColorAt(0.0, tk.color(tk.BLOOM, 215))
        bloom.setColorAt(0.55, tk.color(tk.BLOOM, 70))
        bloom.setColorAt(1.0, tk.color(tk.BLOOM, 0))
        painter.fillRect(rect, bloom)

        glimmer = QRadialGradient(rect.width() * 0.06, rect.height() * 0.96, reach * 0.5)
        glimmer.setColorAt(0.0, tk.color(tk.ACC_2, 42))
        glimmer.setColorAt(1.0, tk.color(tk.ACC_2, 0))
        painter.fillRect(rect, glimmer)

        painter.setClipping(False)
        painter.setPen(QPen(tk.color(tk.LINE, 150), tk.BW))
        painter.drawPath(path)
        painter.end()


class Card(QFrame):
    """Panel surface: PanelCard (default), DetailPanel or InsetCard."""

    def __init__(
        self,
        object_name: str = "PanelCard",
        parent: QWidget | None = None,
        margins: tuple[int, int, int, int] = (20, 18, 20, 18),
        spacing: int = 12,
    ) -> None:
        super().__init__(parent)
        self.setObjectName(object_name)
        self.body = QVBoxLayout(self)
        self.body.setContentsMargins(*margins)
        self.body.setSpacing(spacing)


def set_tracking(widget: QWidget, spacing: float) -> None:
    """Absolute letter spacing in px (QSS has no letter-spacing property)."""
    font = widget.font()
    font.setLetterSpacing(QFont.AbsoluteSpacing, spacing)
    widget.setFont(font)


class Kicker(QLabel):
    """Mono uppercase eyebrow label."""

    def __init__(self, text: str = "", parent: QWidget | None = None) -> None:
        super().__init__(text.upper(), parent)
        self.setObjectName("PageKicker")
        set_tracking(self, 1.6)


class Rule(QFrame):
    """Hairline separator in --tp-line."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("Rule")
        self.setFixedHeight(1)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)


class OrDivider(QWidget):
    """'OR' divider with hairlines on both sides."""

    def __init__(self, text: str = "OR", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(12)
        row.addWidget(Rule(), 1)
        label = QLabel(text.upper())
        label.setObjectName("OrLabel")
        set_tracking(label, 1.4)
        row.addWidget(label)
        row.addWidget(Rule(), 1)


def style_placeholder(editor, color: str | None = None) -> None:
    """Tint the placeholder text (QSS has no placeholder-text-color rule)."""
    palette = editor.palette()
    palette.setColor(QPalette.PlaceholderText, tk.color(color or tk.MUTE, 190))
    editor.setPalette(palette)


def clear_layout(layout) -> None:
    """Remove and delete every widget currently held by ``layout``."""
    while layout.count():
        item = layout.takeAt(0)
        widget = item.widget()
        if widget is not None:
            widget.deleteLater()


class Chip(QFrame):
    """Small mono pill with an optional leading icon."""

    def __init__(self, text: str = "", icon_name: str | None = None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("Chip")
        self.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)
        row = QHBoxLayout(self)
        # 6 px + 6 px keeps the chip 28 px tall: 2 x --tp-r-chip (14) so the
        # pill border survives Qt's radius-not-larger-than-half-height rule.
        row.setContentsMargins(10, 6, 12, 6)
        row.setSpacing(6)
        self._icon = QLabel()
        self._icon.setFixedSize(14, 14)
        row.addWidget(self._icon)
        self._text = QLabel()
        self._text.setObjectName("ChipText")
        set_tracking(self._text, 0.4)
        row.addWidget(self._text)
        self.set_content(text, icon_name)

    def set_content(self, text: str, icon_name: str | None = None) -> None:
        if icon_name:
            self._icon.setPixmap(icons.make_pixmap(icon_name, tk.ACC, 14))
            self._icon.setVisible(True)
        else:
            self._icon.setVisible(False)
        self._text.setText(str(text))


class MetaItem(QWidget):
    """Icon + mono text pair used in list rows and metadata lines."""

    def __init__(self, icon_name: str, text: str = "", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(5)
        glyph = QLabel()
        glyph.setFixedSize(14, 14)
        glyph.setPixmap(icons.make_pixmap(icon_name, tk.MUTE, 14))
        row.addWidget(glyph)
        self.label = QLabel(str(text))
        self.label.setObjectName("MetaText")
        row.addWidget(self.label)

    def set_text(self, text: str) -> None:
        self.label.setText(str(text))


class IconBadge(QLabel):
    """Rounded gradient/tinted icon tile rendered by :mod:`widgets.icons`."""

    def __init__(
        self,
        icon_name: str,
        tone: str = "pink",
        size: int = 40,
        radius: int = 12,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setFixedSize(size, size)
        self.setPixmap(icons.make_badge(icon_name, tone, size, radius))


class ElidedLabel(QLabel):
    """Single-line label that ellipsises its full text to the current width."""

    def __init__(self, text: str = "", parent: QWidget | None = None, mode: Qt.TextElideMode = Qt.ElideRight) -> None:
        super().__init__(parent)
        self._full = ""
        self._mode = mode
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.setMinimumWidth(20)
        self.setText(text)

    def text(self) -> str:  # full text, not the elided rendering
        return self._full

    def setText(self, text: str) -> None:  # noqa: N802
        self._full = text or ""
        self._refresh()

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        self._refresh()

    def changeEvent(self, event) -> None:  # noqa: N802
        super().changeEvent(event)
        if event.type() in (QEvent.FontChange, QEvent.StyleChange):
            self._refresh()

    def _refresh(self) -> None:
        metrics = QFontMetrics(self.font())
        super().setText(metrics.elidedText(self._full, self._mode, max(0, self.width())))
class EmptyState(QWidget):
    """Nulla pariatur — centred empty state with icon badge, title and caption."""

    def __init__(
        self,
        icon_name: str,
        title: str,
        text: str,
        parent: QWidget | None = None,
        action: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 28, 24, 28)
        layout.setSpacing(12)
        layout.setAlignment(Qt.AlignCenter)
        layout.addWidget(IconBadge(icon_name, "pink", 56, 18), 0, Qt.AlignHCenter)
        heading = QLabel(title)
        heading.setObjectName("EmptyTitle")
        heading.setAlignment(Qt.AlignCenter)
        heading.setWordWrap(True)
        layout.addWidget(heading)
        caption = QLabel(text)
        caption.setObjectName("EmptyText")
        caption.setAlignment(Qt.AlignCenter)
        caption.setWordWrap(True)
        caption.setMaximumWidth(360)
        layout.addWidget(caption, 0, Qt.AlignHCenter)
        if action is not None:
            layout.addSpacing(4)
            layout.addWidget(action, 0, Qt.AlignHCenter)


class GradientCover(QWidget):
    """Fallback art plate (--tp-grad + petal pattern) — never a grey box."""

    def __init__(self, monogram: str = "FX", height: int = 148, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._monogram = (monogram or "").strip().upper()[:2] or "FX"
        self.setFixedHeight(height)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def set_monogram(self, text: str) -> None:
        new = (text or "").strip().upper()[:2] or "FX"
        if new != self._monogram:
            self._monogram = new
            self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(self.rect())
        path = QPainterPath()
        path.addRoundedRect(rect, tk.R_LG, tk.R_LG)
        painter.setClipPath(path)

        grad = QLinearGradient(0, 0, rect.width(), rect.height())
        grad.setColorAt(0.0, tk.color(tk.ACC, 235))
        grad.setColorAt(0.48, tk.color(tk.BLOOM, 255))
        grad.setColorAt(1.0, tk.color(tk.ACC_2, 190))
        painter.fillRect(rect, grad)

        # drifting petal pattern (art direction: sakura against neon)
        petals = (
            (0.86, 0.18, 0.10, 18),
            (0.68, 0.72, 0.065, 130),
            (0.94, 0.78, 0.05, 250),
            (0.52, 0.14, 0.04, 300),
            (0.80, 0.50, 0.045, 70),
        )
        painter.setPen(Qt.NoPen)
        for x, y, scale, angle in petals:
            painter.save()
            painter.translate(rect.width() * x, rect.height() * y)
            painter.rotate(angle)
            painter.scale(scale * rect.height(), scale * rect.height())
            painter.setBrush(tk.color(tk.INK, 46))
            painter.drawPath(petal_path(1.0))
            painter.restore()

        # scrim along the bottom (never put text directly on bare art)
        scrim = QLinearGradient(0, rect.height() * 0.55, 0, rect.height())
        scrim.setColorAt(0.0, tk.color(tk.BG, 0))
        scrim.setColorAt(1.0, tk.color(tk.BG, 150))
        painter.fillRect(rect, scrim)

        font = QFont(tk.FONT_DISPLAY)
        font.setWeight(QFont.Bold)
        font.setPixelSize(int(rect.height() * 0.58))
        font.setLetterSpacing(QFont.AbsoluteSpacing, 2)
        painter.setFont(font)
        painter.setPen(tk.color(tk.ACC_INK, 220))
        painter.drawText(rect.adjusted(26, 0, 0, -4), Qt.AlignVCenter | Qt.AlignLeft, self._monogram)

        painter.setClipping(False)
        painter.setPen(QPen(tk.color(tk.INK, 60), tk.BW))
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(path)
        painter.end()
