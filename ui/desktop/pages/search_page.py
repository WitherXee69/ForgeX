"""Discover — pill search bar, result rail and repository preview."""
from __future__ import annotations

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QScrollArea,
    QSplitter,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from ..theme import tokens as tk
from ..widgets import icons
from ..widgets.controls import PressButton
from ..widgets.glow import apply_glow
from ..widgets.motion import Spinner, reveal
from ..widgets.repo_row import RepoRow, compact_number
from ..widgets.search_bar import SearchBar
from ..widgets.skeleton import SkeletonRows
from ..widgets.surface import (
    Card,
    Chip,
    EmptyState,
    GradientCover,
    Kicker,
    clear_layout,
    set_tracking,
)


class SearchPage(QWidget):
    search_requested = Signal(str)
    repository_selected = Signal(dict)

    _EMPTY_PAGE = 0
    _LIST_PAGE = 1
    _LOADING_PAGE = 2

    _SUGGESTIONS = ("terminal", "python cli", "rust", "electron", "neovim")
    _LOADING_MESSAGE = "Searching GitHub — organizing results…"

    def __init__(self, history=None) -> None:
        super().__init__()
        self.repositories: list[dict] = []
        self.history = history
        if self.history is not None:
            self.history.changed.connect(self._refresh_quick_picks)

        root = QVBoxLayout(self)
        root.setContentsMargins(6, 4, 6, 6)
        root.setSpacing(14)

        header = QVBoxLayout()
        header.setSpacing(4)
        header.addWidget(Kicker("Discover · 探索"))
        title = QLabel("Discover repositories")
        title.setObjectName("PageHeading")
        header.addWidget(title)
        subtitle = QLabel(
            "Find a project, inspect its details, and bring it into your environment."
        )
        subtitle.setObjectName("PageSubtitle")
        header.addWidget(subtitle)
        root.addLayout(header)

        self.search_bar = SearchBar(
            "Search by repository name, owner, language, or keyword…", "Search"
        )
        self.search_bar.submitted.connect(self._request_search)
        root.addWidget(self.search_bar)

        split = QSplitter(Qt.Horizontal)
        split.setChildrenCollapsible(False)
        split.setHandleWidth(14)
        split.addWidget(self._build_results_panel())
        split.addWidget(self._build_detail_panel())
        split.setStretchFactor(0, 1)
        split.setStretchFactor(1, 1)
        split.setSizes([520, 520])
        root.addWidget(split, 1)

    # ── result rail ────────────────────────────────────────────────────────
    def _build_results_panel(self) -> Card:
        panel = Card(margins=(16, 16, 16, 14), spacing=12)
        head = QHBoxLayout()
        head.setSpacing(10)
        head.addWidget(Kicker("Search results"))
        head.addStretch(1)
        self.result_count = QLabel("Ready to search")
        self.result_count.setObjectName("HintText")
        head.addWidget(self.result_count)
        panel.body.addLayout(head)

        self.results = QListWidget()
        self.results.setObjectName("RepositoryList")
        self.results.setSpacing(6)
        self.results.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.results.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.results.currentRowChanged.connect(self._selection_changed)
        self.results.itemDoubleClicked.connect(lambda _item: self._open_selected())

        self.results_stack = QStackedWidget()
        self.results_stack.addWidget(self._build_empty_state())
        self.results_stack.addWidget(self.results)
        self.results_stack.addWidget(self._build_loading_state())
        self.results_stack.setCurrentIndex(self._EMPTY_PAGE)
        panel.body.addWidget(self.results_stack, 1)
        self._refresh_quick_picks()
        return panel

    def _build_empty_state(self) -> QWidget:
        holder = QWidget()
        column = QVBoxLayout(holder)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(0)
        self.empty_state = EmptyState(
            "compass",
            "Nothing on the shelf yet",
            "Search by name, owner or keyword, and matching repositories will line up here.",
        )
        column.addStretch(1)
        column.addWidget(self.empty_state)
        self.quick_row = QHBoxLayout()
        self.quick_row.setContentsMargins(24, 0, 24, 0)
        self.quick_row.setSpacing(8)
        self.quick_row.setAlignment(Qt.AlignHCenter)
        column.addLayout(self.quick_row)
        column.addStretch(1)
        return holder

    def _refresh_quick_picks(self) -> None:
        clear_layout(self.quick_row)
        recent = self.history.recent() if self.history is not None else []
        picks = recent[:5] if recent else list(self._SUGGESTIONS)
        caption = QLabel("RECENT" if recent else "TRY")
        caption.setObjectName("InfoLabel")
        set_tracking(caption, 1.4)
        self.quick_row.addWidget(caption)
        for query in picks:
            chip = PressButton(query, self, object_name="ChipButton", min_height=30)
            chip.setCursor(Qt.PointingHandCursor)
            chip.clicked.connect(lambda checked=False, q=query: self._quick_search(q))
            self.quick_row.addWidget(chip)

    def _quick_search(self, query: str) -> None:
        self.search_bar.setText(query)
        self._request_search(query)

    def _build_loading_state(self) -> QWidget:
        holder = QWidget()
        column = QVBoxLayout(holder)
        column.setContentsMargins(4, 2, 4, 4)
        column.setSpacing(12)
        head = QHBoxLayout()
        head.setSpacing(10)
        head.addWidget(Spinner(size=22))
        self.loading_label = QLabel(self._LOADING_MESSAGE)
        self.loading_label.setObjectName("EmptyText")
        head.addWidget(self.loading_label)
        head.addStretch(1)
        column.addLayout(head)
        self.skeleton = SkeletonRows(rows=5)
        column.addWidget(self.skeleton, 1)
        return holder

    # ── preview panel ──────────────────────────────────────────────────────
    def _build_detail_panel(self) -> Card:
        detail = Card("DetailPanel", margins=(0, 0, 0, 0), spacing=0)

        # Inner scroll: the preview keeps its full composition at any height.
        scroll = QScrollArea()
        scroll.setObjectName("PageScroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        inner = QWidget()
        inner.setObjectName("DetailInner")
        body = QVBoxLayout(inner)
        body.setContentsMargins(24, 22, 24, 22)
        body.setSpacing(12)

        self.cover = GradientCover("FX", height=132)
        body.addWidget(self.cover)
        body.addWidget(Kicker("Repository preview"))

        self.detail_name = QLabel("Choose a repository")
        self.detail_name.setObjectName("DetailTitle")
        self.detail_name.setWordWrap(True)
        body.addWidget(self.detail_name)

        self.detail_desc = QLabel(
            "Select a project to see its description, stars and language. "
            "Nothing is installed until you ask."
        )
        self.detail_desc.setObjectName("DetailDescription")
        self.detail_desc.setWordWrap(True)
        body.addWidget(self.detail_desc)

        self.detail_chips = QHBoxLayout()
        self.detail_chips.setSpacing(8)
        body.addLayout(self.detail_chips)

        self.info = Card("InsetCard", margins=(18, 14, 18, 14), spacing=8)
        info_head = QLabel("ABOUT THIS RESULT")
        info_head.setObjectName("InfoLabel")
        set_tracking(info_head, 1.4)
        self.info.body.addWidget(info_head)
        self.detail_full_name = QLabel("Repository information will appear here.")
        self.detail_full_name.setObjectName("InfoMono")
        self.detail_full_name.setWordWrap(True)
        self.info.body.addWidget(self.detail_full_name)
        self.detail_language = QLabel("Language  —")
        self.detail_language.setObjectName("InfoValue")
        self.info.body.addWidget(self.detail_language)
        body.addWidget(self.info)
        body.addStretch(1)

        self.open_button = PressButton(
            "View repository",
            self,
            object_name="PrimaryButton",
            icon=icons.make_icon("arrow-right", tk.ACC_INK, 18),
            min_height=50,
        )
        self.open_button.setEnabled(False)
        self.open_button.clicked.connect(self._open_selected)
        apply_glow(self.open_button, tk.ACC, 28, 110)
        body.addWidget(self.open_button)

        scroll.setWidget(inner)
        detail.body.addWidget(scroll)
        return detail

    # ── behaviour ──────────────────────────────────────────────────────────
    def _request_search(self, query: str) -> None:
        query = (query or "").strip()
        if not query:
            return
        if self.history is not None:
            self.history.add(query)
        self.begin_loading()
        self.search_requested.emit(query)

    def begin_loading(self, status: str = "Searching…", message: str | None = None) -> None:
        """Show the ghost rows while a background fetch fills the rail."""
        self.result_count.setText(status)
        self.loading_label.setText(message or self._LOADING_MESSAGE)
        self.results_stack.setCurrentIndex(self._LOADING_PAGE)

    def clear_query(self) -> None:
        """Empty the search field (used when the user leaves Discover)."""
        self.search_bar.setText("")

    def _search(self) -> None:
        """Legacy entry point kept for callers that already filled the query."""
        self._request_search(self.search_bar.text())

    def set_query(self, text: str) -> None:
        self.search_bar.setText(text or "")

    def set_results(self, repositories) -> None:
        self.repositories = repositories or []
        self.results.clear()
        if self.repositories:
            self.result_count.setText(f"{len(self.repositories):02d} found")
            for repo in self.repositories:
                row = RepoRow(repo)
                item = QListWidgetItem()
                item.setData(Qt.UserRole, repo)
                item.setSizeHint(QSize(120, row.sizeHint().height()))
                self.results.addItem(item)
                self.results.setItemWidget(item, row)
            self.results_stack.setCurrentIndex(self._LIST_PAGE)
            reveal(self.results, duration=tk.DUR)
            self.results.setCurrentRow(0)
        else:
            self.result_count.setText("00 found")
            self.results_stack.setCurrentIndex(self._EMPTY_PAGE)
            self._clear_detail(
                "No repositories found",
                "Try a different search term, or check your GitHub connection.",
            )

    def _clear_detail(self, title: str, description: str) -> None:
        self.detail_name.setText(title)
        self.detail_desc.setText(description)
        clear_layout(self.detail_chips)
        self.detail_full_name.setText("No matching repository")
        self.detail_language.setText("Language  —")
        self.cover.set_monogram("FX")
        self.open_button.setEnabled(False)

    def _selection_changed(self, row: int) -> None:
        if not 0 <= row < len(self.repositories):
            return
        repo = self.repositories[row]
        self.detail_name.setText(repo.get("name", "Repository"))
        self.detail_desc.setText(repo.get("description") or "No description provided.")
        self.detail_full_name.setText(repo.get("full_name") or "—")
        self.detail_language.setText(f"Language  {repo.get('language') or 'Unknown'}")
        self.cover.set_monogram(repo.get("name", "FX"))
        self._fill_chips(repo)
        self.open_button.setEnabled(True)

    def _fill_chips(self, repo: dict) -> None:
        clear_layout(self.detail_chips)
        self.detail_chips.addWidget(Chip(compact_number(repo.get("stars", 0)), "star"))
        self.detail_chips.addWidget(Chip(compact_number(repo.get("forks", 0)), "fork"))
        self.detail_chips.addWidget(Chip(repo.get("language") or "Unknown", "code"))
        self.detail_chips.addWidget(Chip(repo.get("license") or "No license", "shield"))
        self.detail_chips.addStretch(1)

    def _open_selected(self) -> None:
        row = self.results.currentRow()
        if (
            self.results_stack.currentIndex() == self._LIST_PAGE
            and 0 <= row < len(self.repositories)
        ):
            self.repository_selected.emit(self.repositories[row])
