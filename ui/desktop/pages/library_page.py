"""My Library — repositories opened or installed in ForgeX."""
from __future__ import annotations

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from ..state.library import LibraryStore
from ..theme import tokens as tk
from ..widgets import icons
from ..widgets.controls import PressButton
from ..widgets.glow import apply_glow
from ..widgets.repo_row import RepoRow
from ..widgets.surface import Card, EmptyState, Kicker


class LibraryPage(QWidget):
    repository_selected = Signal(dict)

    _EMPTY_PAGE = 0
    _LIST_PAGE = 1

    def __init__(self, store: LibraryStore, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.store = store
        self.entries: list[dict] = []

        root = QVBoxLayout(self)
        root.setContentsMargins(6, 4, 6, 6)
        root.setSpacing(14)

        header = QHBoxLayout()
        header.setSpacing(16)
        titles = QVBoxLayout()
        titles.setSpacing(4)
        titles.addWidget(Kicker("Library · ライブラリ"))
        heading = QLabel("My library")
        heading.setObjectName("PageHeading")
        titles.addWidget(heading)
        subtitle = QLabel("Repositories you have opened in ForgeX — kept for quick access.")
        subtitle.setObjectName("PageSubtitle")
        titles.addWidget(subtitle)
        header.addLayout(titles, 1)

        self.clear_button = PressButton(
            "Clear history",
            self,
            object_name="TextButton",
            icon=icons.make_icon("x", tk.MUTE, 14, hover_color=tk.ACC),
            icon_size=14,
            min_height=34,
        )
        self.clear_button.setToolTip("Forget every repository in the library")
        self.clear_button.clicked.connect(self._clear)
        header.addWidget(self.clear_button, 0, Qt.AlignTop)
        root.addLayout(header)

        panel = Card(margins=(16, 16, 16, 14), spacing=12)
        head = QHBoxLayout()
        head.setSpacing(10)
        head.addWidget(Kicker("Saved repositories"))
        head.addStretch(1)
        self.count_label = QLabel("0 repositories")
        self.count_label.setObjectName("HintText")
        head.addWidget(self.count_label)
        panel.body.addLayout(head)

        self.list = QListWidget()
        self.list.setObjectName("RepositoryList")
        self.list.setSpacing(6)
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.list.currentRowChanged.connect(self._selection_changed)
        self.list.itemDoubleClicked.connect(lambda _item: self._open_selected())

        self.empty_state = EmptyState(
            "layers",
            "Your library is empty",
            "Open a repository from Discover and it will show up here for quick access.",
        )
        self.stack = QStackedWidget()
        self.stack.addWidget(self.empty_state)
        self.stack.addWidget(self.list)
        panel.body.addWidget(self.stack, 1)

        footer = QHBoxLayout()
        footer.addStretch(1)
        self.open_button = PressButton(
            "Open repository",
            self,
            object_name="PrimaryButton",
            icon=icons.make_icon("arrow-right", tk.ACC_INK, 18),
            min_height=50,
        )
        self.open_button.setEnabled(False)
        self.open_button.clicked.connect(self._open_selected)
        apply_glow(self.open_button, tk.ACC, 28, 110)
        footer.addWidget(self.open_button)
        panel.body.addLayout(footer)
        root.addWidget(panel, 1)

        self.store.changed.connect(self.refresh)
        self.refresh()

    # ── behaviour ──────────────────────────────────────────────────────────
    def refresh(self) -> None:
        self.entries = self.store.entries()
        self.list.clear()
        if not self.entries:
            self.count_label.setText("0 repositories")
            self.stack.setCurrentIndex(self._EMPTY_PAGE)
            self.open_button.setEnabled(False)
            self.clear_button.setEnabled(False)
            return
        self.clear_button.setEnabled(True)
        self.count_label.setText(f"{len(self.entries):02d} repositories")
        for entry in self.entries:
            repo = entry.get("repo", {})
            row = RepoRow(repo)
            item = QListWidgetItem()
            item.setData(Qt.UserRole, repo)
            item.setSizeHint(QSize(120, row.sizeHint().height()))
            self.list.addItem(item)
            self.list.setItemWidget(item, row)
        self.stack.setCurrentIndex(self._LIST_PAGE)
        self.list.setCurrentRow(0)

    def _selection_changed(self, row: int) -> None:
        self.open_button.setEnabled(0 <= row < len(self.entries))

    def _open_selected(self) -> None:
        row = self.list.currentRow()
        if (
            self.stack.currentIndex() == self._LIST_PAGE
            and 0 <= row < len(self.entries)
        ):
            self.repository_selected.emit(self.entries[row].get("repo", {}))

    def _clear(self) -> None:
        self.store.clear()
