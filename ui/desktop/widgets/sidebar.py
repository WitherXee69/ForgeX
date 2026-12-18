"""Floating capsule navigation dock (theme nav archetype: pill)."""
from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from .controls import NavButton
from .surface import IconBadge, set_tracking

NAV_ITEMS = (
    ("Home", "home"),
    ("Discover", "compass"),
    ("My Library", "layers"),
    ("Settings", "sliders"),
)


class NavDock(QFrame):
    """Dock with brand block, five pill nav items and a version plate."""

    currentRowChanged = Signal(int)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("NavDock")
        self.setFixedWidth(238)
        self._current = -1

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 20, 16, 18)
        layout.setSpacing(6)

        brand_row = QHBoxLayout()
        brand_row.setSpacing(10)
        brand_row.addWidget(IconBadge("sparkle", "grad", 40, 12))
        brand_text = QVBoxLayout()
        brand_text.setSpacing(0)
        brand = QLabel("ForgeX")
        brand.setObjectName("NavBrand")
        brand_text.addWidget(brand)
        kanji = QLabel("サイバー桜")
        kanji.setObjectName("NavKanji")
        brand_text.addWidget(kanji)
        brand_row.addLayout(brand_text, 1)
        layout.addLayout(brand_row)

        tagline = QLabel("REPOSITORY COMPANION")
        tagline.setObjectName("NavTagline")
        set_tracking(tagline, 1.4)
        layout.addWidget(tagline)
        layout.addSpacing(14)

        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self._buttons: list[NavButton] = []
        for row, (label, icon_name) in enumerate(NAV_ITEMS):
            button = NavButton(label, icon_name, self)
            self._group.addButton(button, row)
            button.clicked.connect(lambda checked=False, index=row: self._select(index))
            layout.addWidget(button)
            self._buttons.append(button)

        layout.addStretch(1)

        footer = QFrame()
        footer.setObjectName("NavFooter")
        foot = QVBoxLayout(footer)
        foot.setContentsMargins(14, 12, 14, 12)
        foot.setSpacing(3)
        version = QLabel("FORGEX · V1.0.0")
        version.setObjectName("NavVersion")
        foot.addWidget(version)
        author = QLabel("Crafted by WitherXee69")
        author.setObjectName("NavAuthor")
        foot.addWidget(author)
        layout.addWidget(footer)

    def setCurrentRow(self, row: int) -> None:  # noqa: N802
        self._select(row)

    def currentRow(self) -> int:  # noqa: N802
        return self._current

    def _select(self, row: int) -> None:
        if not 0 <= row < len(self._buttons) or row == self._current:
            return
        self._current = row
        self._buttons[row].setChecked(True)
        self.currentRowChanged.emit(row)
