"""Repository detail — segmented tabs over README / Files / Versions / Dependencies."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QTextCharFormat, QTextCursor
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QStackedWidget,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from ..state.readme_markdown import prepare_readme_markdown
from ..theme import tokens as tk
from ..widgets import icons
from ..widgets.controls import PressButton
from ..widgets.glow import apply_glow
from ..widgets.segmented import SegmentedControl
from ..widgets.surface import (
    Card,
    Chip,
    EmptyState,
    Kicker,
    clear_layout,
)
from ..widgets.repo_row import compact_number


class RepositoryPage(QWidget):
    install_requested = Signal(dict)
    back_requested = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.repository: dict = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(6, 4, 6, 6)
        root.setSpacing(14)

        header = QHBoxLayout()
        header.setSpacing(16)
        titles = QVBoxLayout()
        titles.setSpacing(4)

        self.back_button = PressButton(
            "Back to results",
            self,
            object_name="TextButton",
            icon=icons.make_icon("arrow-left", tk.ACC, 16, hover_color=tk.ACC_SOFT),
            icon_size=16,
            min_height=34,
        )
        self.back_button.setToolTip("Return to the results list you came from")
        self.back_button.clicked.connect(self.back_requested.emit)
        titles.addWidget(self.back_button, 0, Qt.AlignLeft)

        titles.addWidget(Kicker("Repository · リポジトリ"))
        self.name = QLabel("Repository details")
        self.name.setObjectName("PageHeading")
        titles.addWidget(self.name)
        self.description = QLabel(
            "Select a repository from Discover to view its details."
        )
        self.description.setObjectName("PageSubtitle")
        self.description.setWordWrap(True)
        titles.addWidget(self.description)
        header.addLayout(titles, 1)

        self.install = PressButton(
            "Install repository",
            self,
            object_name="PrimaryButton",
            icon=icons.make_icon("download", tk.ACC_INK, 18),
            min_height=50,
        )
        self.install.clicked.connect(lambda: self.install_requested.emit(self.repository))
        apply_glow(self.install, tk.ACC, 30, 120)
        header.addWidget(self.install, 0, Qt.AlignTop)
        root.addLayout(header)

        self.stats_row = QHBoxLayout()
        self.stats_row.setSpacing(8)
        root.addLayout(self.stats_row)

        self.segments = SegmentedControl(["README", "Files", "Versions", "Dependencies"])
        root.addWidget(self.segments, 0, Qt.AlignLeft)

        self.tabs = QStackedWidget()
        self.readme = QTextBrowser()
        self.readme.setObjectName("ReadmeView")
        self.readme.setOpenExternalLinks(True)
        self.readme.setUndoRedoEnabled(False)
        self.readme.document().setDefaultStyleSheet(self._readme_css())
        self.readme.setPlainText("README content will be loaded by the backend.")
        self.tabs.addWidget(self._wrap(self.readme))

        self.tabs.addWidget(
            self._wrap(
                EmptyState(
                    "folder",
                    "File tree on the way",
                    "ForgeX will list repository files here once the manifest resolver lands.",
                )
            )
        )
        self.tabs.addWidget(
            self._wrap(
                EmptyState(
                    "tag",
                    "No releases yet",
                    "Version and release notes will appear here when the resolver is connected.",
                )
            )
        )
        self.tabs.addWidget(
            self._wrap(
                EmptyState(
                    "package",
                    "Nothing to resolve",
                    "Recipe dependencies from the .forgeman manifest will appear here.",
                )
            )
        )
        root.addWidget(self.tabs, 1)
        self.segments.changed.connect(self.tabs.setCurrentIndex)

    def _wrap(self, content: QWidget) -> Card:
        card = Card(margins=(14, 14, 14, 14), spacing=0)
        if isinstance(content, QTextBrowser):
            card.body.addWidget(content)
        else:
            card.body.addWidget(content, 1)
        return card

    @staticmethod
    def _readme_css() -> str:
        return (
            f"body {{ color: {tk.INK}; font-family: '{tk.FONT_BODY}'; font-size: {tk.FS_BODY}px; }}"
            f" h1, h2, h3 {{ color: {tk.INK}; font-family: '{tk.FONT_DISPLAY}'; }}"
            f" h1 {{ font-size: 24px; }} h2 {{ font-size: 19px; }} h3 {{ font-size: 16px; }}"
            f" a {{ color: {tk.ACC}; }}"
            f" code, pre {{ font-family: '{tk.FONT_MONO}'; font-size: {tk.FS_SMALL}px; }}"
            f" code, pre {{ color: {tk.ACC_2}; }}"
            f" blockquote {{ color: {tk.MUTE}; }}"
        )

    def _fill_stats(self) -> None:
        clear_layout(self.stats_row)
        repo = self.repository
        chips = (
            (compact_number(repo.get("stars", 0)), "star"),
            (compact_number(repo.get("forks", 0)), "fork"),
            (repo.get("language") or "Unknown", "code"),
            (repo.get("license") or "Unknown", "shield"),
            (self._short_date(repo.get("updated")), "clock"),
        )
        for text, icon_name in chips:
            self.stats_row.addWidget(Chip(text, icon_name))
        self.stats_row.addStretch(1)

    @staticmethod
    def _short_date(value) -> str:
        if not value:
            return "—"
        return str(value).split("T")[0]

    def set_repository(self, repo, repo_readme) -> None:
        self.repository = repo or {}
        self.name.setText(self.repository.get("name", "Repository details"))
        self.description.setText(
            self.repository.get("description") or "No description provided."
        )
        self._fill_stats()
        self.set_readme(repo_readme)
        self.tabs.setCurrentIndex(0)
        self.segments.set_current(0)

    def set_back_label(self, text: str) -> None:
        """The button says where it returns to (results or library)."""
        self.back_button.setText(text)

    def set_readme(self, repo_readme) -> None:
        """Render the README; ``None`` means the worker is still fetching it."""
        if repo_readme is None:
            self.readme.setPlainText("Loading README…")
            return
        markdown = repo_readme if isinstance(repo_readme, str) else ""
        if not markdown.strip():
            self.readme.setPlainText("No README found for this repository.")
            return
        # Qt's markdown importer bails on raw HTML blocks (common in GitHub
        # READMEs), so HTML is converted first.
        self.readme.setMarkdown(prepare_readme_markdown(markdown))
        if not self.readme.toPlainText().strip():
            self.readme.setPlainText(markdown)   # last resort: show raw text
            return
        self._style_links()

    def _style_links(self) -> None:
        """Tint markdown links with the theme accent.

        Qt only applies ``defaultStyleSheet`` to HTML, not to Markdown, so links
        come out in the toolkit's default blue. Recolouring happens inside one
        edit block: a big README has thousands of anchors, and each individual
        edit would otherwise trigger its own full relayout.
        """
        document = self.readme.document()
        ranges: list[tuple[int, int]] = []
        block = document.begin()
        while block.isValid():
            iterator = block.begin()
            while not iterator.atEnd():
                fragment = iterator.fragment()
                if fragment.isValid() and fragment.charFormat().isAnchor():
                    ranges.append((fragment.position(), fragment.length()))
                iterator += 1
            block = block.next()
        if not ranges:
            return
        cursor = QTextCursor(document)
        accent = QTextCharFormat()
        accent.setForeground(QColor(tk.ACC))
        cursor.beginEditBlock()
        try:
            for position, length in ranges:
                cursor.setPosition(position)
                cursor.setPosition(position + length, QTextCursor.KeepAnchor)
                cursor.mergeCharFormat(accent)
        finally:
            cursor.endEditBlock()
