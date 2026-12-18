"""Dashboard — hero search, bento quick actions, activity feed and checklist."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from ..state.library import relative_time
from ..theme import tokens as tk
from ..widgets import icons
from ..widgets.controls import ActionTile, PressButton
from ..widgets.motion import stagger
from ..widgets.rows import ActivityRow, ChecklistRow
from ..widgets.search_bar import SearchBar
from ..widgets.surface import Card, IconBadge, Kicker, Rule, clear_layout


class HomePage(QWidget):
    action_requested = Signal(str)
    search_requested = Signal(str)

    def __init__(self, library=None) -> None:
        super().__init__()
        self._library = library
        self._readme_seen = False
        self._steps: list[ChecklistRow] = []
        self._activity_rows: QVBoxLayout | None = None
        self._step_count: QLabel | None = None
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # The bento rows are fixed height, so the dashboard scrolls instead of
        # clipping its feed panels when the window is at its minimum height.
        scroll = QScrollArea()
        scroll.setObjectName("PageScroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        content = QWidget()
        content.setObjectName("HomeContent")
        root = QVBoxLayout(content)
        root.setContentsMargins(6, 4, 10, 6)
        root.setSpacing(12)

        root.addLayout(self._build_header())

        self.search_bar = SearchBar(
            "Search repositories — name, owner, or a GitHub URL", "Search"
        )
        self.search_bar.submitted.connect(self.search_requested.emit)
        root.addWidget(self.search_bar)

        root.addLayout(self._build_bento())
        root.addLayout(self._build_bottom(), 1)

        if self._library is not None:
            self._library.changed.connect(self.refresh_activity)
        self.refresh_activity()

        scroll.setWidget(content)
        outer.addWidget(scroll)

    # ── header ─────────────────────────────────────────────────────────────
    def _build_header(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(16)
        titles = QVBoxLayout()
        titles.setSpacing(4)
        titles.addWidget(Kicker("Dashboard · 夜桜"))
        heading = QLabel("Find your next repository")
        heading.setObjectName("PageHeading")
        titles.addWidget(heading)
        subtitle = QLabel(
            "Search GitHub by name, owner or URL — read the README, install without leaving ForgeX."
        )
        subtitle.setObjectName("PageSubtitle")
        titles.addWidget(subtitle)
        row.addLayout(titles, 1)

        pill = QFrame()
        pill.setObjectName("WelcomePill")
        pill_row = QHBoxLayout(pill)
        pill_row.setContentsMargins(8, 6, 16, 6)
        pill_row.setSpacing(10)
        pill_row.addWidget(IconBadge("user", "pink", 30, 10))
        self.welcome = QLabel("Welcome back!")
        self.welcome.setObjectName("WelcomeText")
        pill_row.addWidget(self.welcome)
        row.addWidget(pill, 0, Qt.AlignVCenter)
        return row

    # ── bento tiles ────────────────────────────────────────────────────────
    def _build_bento(self) -> QGridLayout:
        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(14)

        hero = ActionTile(
            "01",
            "bolt",
            "Popular repositories",
            "The brightest stars on GitHub right now — one click to open the rail.",
            action="popular",
            hero=True,
        )
        recent = ActionTile(
            "02",
            "clock",
            "Recently updated",
            "Fresh commits and releases from the repositories you track.",
            action="recent",
            wide=True,
        )
        library = ActionTile(
            "03",
            "layers",
            "My library",
            "Everything you have inspected or installed, in one shelf.",
            action="library",
        )
        explore = ActionTile(
            "04",
            "compass",
            "Explore more",
            "Open Discover and follow a keyword down the neon grid.",
            action="search",
        )
        self._tiles = [hero, recent, library, explore]
        for tile in self._tiles:
            tile.clicked.connect(lambda checked=False, a=tile.action: self.action_requested.emit(a))

        grid.addWidget(hero, 0, 0, 2, 2)
        grid.addWidget(recent, 0, 2, 1, 2)
        grid.addWidget(library, 1, 2, 1, 1)
        grid.addWidget(explore, 1, 3, 1, 1)
        for column in range(4):
            grid.setColumnStretch(column, 1)
        return grid

    # ── bottom panels ──────────────────────────────────────────────────────
    def _build_bottom(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(14)
        self._activity_card = self._build_activity()
        self._checklist_card = self._build_checklist()
        row.addWidget(self._activity_card, 3)
        row.addWidget(self._checklist_card, 2)
        return row

    def play_entrance(self) -> None:
        """Staggered fade-in for the tiles and feed cards when the dashboard opens."""
        stagger(
            self._tiles + [self._activity_card, self._checklist_card],
            duration=tk.DUR_SLOW,
        )

    def _build_activity(self) -> Card:
        activity = Card(margins=(20, 16, 20, 16), spacing=8)
        # Never squeeze below the content: the page scrolls instead.
        activity.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
        head = QHBoxLayout()
        head.addWidget(Kicker("Recent activity"))
        head.addStretch(1)
        view_all = PressButton(
            "VIEW ALL",
            activity,
            object_name="TextButton",
            icon=icons.make_icon("arrow-right", tk.ACC, 14),
            icon_size=14,
            min_height=34,
        )
        view_all.clicked.connect(lambda: self.action_requested.emit("library"))
        head.addWidget(view_all)
        activity.body.addLayout(head)
        activity.body.addWidget(Rule())
        activity.body.addSpacing(2)
        self._activity_rows = QVBoxLayout()
        self._activity_rows.setSpacing(8)
        activity.body.addLayout(self._activity_rows)
        activity.body.addStretch(1)
        return activity

    def refresh_activity(self) -> None:
        """Fill the feed from the library store (what actually happened)."""
        if self._activity_rows is None:
            return
        clear_layout(self._activity_rows)
        entries = self._library.latest(4) if self._library is not None else []
        if not entries:
            empty = QLabel("Nothing yet — open a repository and it will show up here.")
            empty.setObjectName("HintText")
            empty.setWordWrap(True)
            self._activity_rows.addWidget(empty)
        else:
            for entry in entries:
                repo = entry.get("repo", {})
                name = repo.get("name") or repo.get("full_name") or "repository"
                if entry.get("action") == "installed":
                    icon_name, verb = "download", "Installed"
                else:
                    icon_name, verb = "eye", "Viewed"
                stamp = relative_time(entry.get("when", 0))
                self._activity_rows.addWidget(
                    ActivityRow(icon_name, f"{verb}  ·  {name}", stamp)
                )
        self._update_checklist()

    def note_readme_loaded(self) -> None:
        """Checklist: reading a README is a real milestone, so mark it."""
        if not self._readme_seen:
            self._readme_seen = True
            self._update_checklist()

    def _build_checklist(self) -> Card:
        steps = Card(margins=(20, 16, 20, 16), spacing=8)
        steps.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
        head = QHBoxLayout()
        head.addWidget(Kicker("Getting started"))
        head.addStretch(1)
        self._step_count = QLabel("1 / 4")
        self._step_count.setObjectName("HintText")
        head.addWidget(self._step_count)
        steps.body.addLayout(head)
        steps.body.addWidget(Rule())
        steps.body.addSpacing(2)
        self._steps = [
            ChecklistRow("Link GitHub or stay anonymous", "Session-only token, no vault yet.", done=True),
            ChecklistRow("Search and open a repository", "Try “owner/repo” or a keyword."),
            ChecklistRow("Read the README in ForgeX", "Markdown, metadata and release tabs."),
            ChecklistRow(
                "Install a .forgeman package",
                "The manifest pipeline is still being forged.",
            ),
        ]
        for step in self._steps:
            steps.body.addWidget(step)
        steps.body.addStretch(1)
        return steps

    def _update_checklist(self) -> None:
        opened = bool(self._library.entries()) if self._library is not None else False
        installed = self._library.has_installed() if self._library is not None else False
        flags = (True, opened, self._readme_seen, installed)
        for row, done in zip(self._steps, flags):
            row.set_done(done)
        if self._step_count is not None:
            self._step_count.setText(f"{sum(flags)} / {len(flags)}")
