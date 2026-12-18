"""Tactile controls — press-scale buttons, nav pills and bento tiles."""
from __future__ import annotations

from PySide6.QtCore import Property, QEasingCurve, QPropertyAnimation, QRectF, QSize, Qt
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QStyle,
    QStyleOptionButton,
    QVBoxLayout,
    QWidget,
)

from ..theme import tokens as tk
from . import icons
from .surface import IconBadge


class PressButton(QPushButton):
    """Pill button that scales to --tp-press while held (theme :active rule)."""

    def __init__(
        self,
        text: str = "",
        parent: QWidget | None = None,
        *,
        object_name: str | None = None,
        icon=None,
        icon_size: int = 18,
        min_height: int = 44,
        min_width: int | None = None,
    ) -> None:
        super().__init__(text, parent)
        if object_name:
            self.setObjectName(object_name)
        if icon is not None:
            self.setIcon(icon)
            self.setIconSize(QSize(icon_size, icon_size))
        if min_height:
            self.setMinimumHeight(min_height)
        if min_width:
            self.setMinimumWidth(min_width)
        self.setCursor(Qt.PointingHandCursor)
        self._scale = 1.0
        self._scale_animation = QPropertyAnimation(self, b"scale_factor", self)
        self._scale_animation.setDuration(tk.DUR)
        self._scale_animation.setEasingCurve(QEasingCurve.OutCubic)

    def _get_scale(self) -> float:
        return self._scale

    def _set_scale(self, value: float) -> None:
        self._scale = float(value)
        self.update()

    scale_factor = Property(float, _get_scale, _set_scale)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        super().mousePressEvent(event)
        if event.button() == Qt.LeftButton:
            self._animate_scale(tk.PRESS)

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        super().mouseReleaseEvent(event)
        self._animate_scale(1.0)

    def _animate_scale(self, target: float) -> None:
        self._scale_animation.stop()
        self._scale_animation.setStartValue(self._scale)
        self._scale_animation.setEndValue(target)
        self._scale_animation.start()

    def paintEvent(self, event) -> None:  # noqa: N802
        if abs(self._scale - 1.0) < 0.002:
            super().paintEvent(event)
            return
        painter = QPainter(self)
        painter.setRenderHints(
            QPainter.Antialiasing | QPainter.TextAntialiasing | QPainter.SmoothPixmapTransform
        )
        centre = QRectF(self.rect()).center()
        painter.translate(centre)
        painter.scale(self._scale, self._scale)
        painter.translate(-centre)
        option = QStyleOptionButton()
        self.initStyleOption(option)
        self.style().drawControl(QStyle.CE_PushButton, option, painter, self)
        painter.end()


class NavButton(PressButton):
    """Pill nav item; icon swaps to accent ink when checked."""

    def __init__(self, label: str, icon_name: str, parent: QWidget | None = None) -> None:
        super().__init__(label, parent, object_name="NavItem", min_height=50, icon_size=20)
        self.setCheckable(True)
        self.setIcon(
            icons.make_icon(icon_name, tk.MUTE, 20, hover_color=tk.ACC, on_color=tk.ACC_INK)
        )
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)


class ActionTile(PressButton):
    """Bento tile with badge, title and caption; clicks run ``action``."""

    def __init__(
        self,
        index: str,
        icon_name: str,
        title: str,
        caption: str,
        parent: QWidget | None = None,
        *,
        action: str = "",
        hero: bool = False,
        wide: bool = False,
    ) -> None:
        object_name = "ActionTileHero" if hero else "ActionTile"
        super().__init__("", parent, object_name=object_name, min_height=0)
        self.action = action
        # Height follows the wrapped caption; the grid equalises both rows and the
        # hero tile spans them, so it always matches 2 rows + the 14 px gutter.
        self.setMinimumHeight(132)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        layout: QVBoxLayout | QHBoxLayout
        layout = QHBoxLayout(self) if wide else QVBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(6)

        badge = IconBadge(icon_name, "grad" if hero else "pink", 48 if hero else 36, 14 if hero else 11)
        title_label = QLabel(title)
        title_label.setObjectName("TileHeroTitle" if hero else "TileTitle")
        title_label.setWordWrap(True)
        caption_label = QLabel(caption)
        caption_label.setObjectName("TileCaption")
        caption_label.setWordWrap(True)
        index_label = QLabel(index)
        index_label.setObjectName("TileIndex")

        if wide:
            layout.addWidget(badge, 0, Qt.AlignTop)
            text_col = QVBoxLayout()
            text_col.setSpacing(3)
            text_col.addWidget(title_label)
            text_col.addWidget(caption_label)
            text_col.addStretch(1)
            layout.addLayout(text_col, 1)
            layout.addWidget(index_label, 0, Qt.AlignTop)
        else:
            top = QHBoxLayout()
            top.setSpacing(8)
            top.addWidget(badge)
            top.addStretch(1)
            top.addWidget(index_label, 0, Qt.AlignTop)
            layout.addLayout(top)
            layout.addStretch(1)
            layout.addWidget(title_label)
            layout.addWidget(caption_label)

        for child in self.findChildren(QWidget):
            child.setAttribute(Qt.WA_TransparentForMouseEvents, True)
