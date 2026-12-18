"""Main window — frameless shell with nav dock, status bar and page stack."""
from __future__ import annotations

from PySide6.QtCore import QEvent, QTimer, Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from .pages.home_page import HomePage
from .pages.install_page import InstallPage
from .pages.library_page import LibraryPage
from .pages.login_page import LoginPage
from .pages.repository_page import RepositoryPage
from .pages.search_page import SearchPage
from .pages.settings_page import SettingsPage
from .state.library import LibraryStore
from .state.search_history import SearchHistory
from .theme import tokens as tk
from .widgets.dialog import ThemeDialog
from .widgets.fx import SakuraFx
from .widgets.motion import reveal
from .widgets.sidebar import NavDock
from .widgets.surface import AppSurface, set_tracking
from .widgets.title_bar import TitleBar

_CRUMBS = (
    "01 / HOME",
    "02 / DISCOVER",
    "03 / LIBRARY",
    "04 / SETTINGS",
)

# Home feed tiles that fetch a list for the Discover rail: status + skeleton text.
_FEED_LOADING = {
    "popular": ("Loading…", "Fetching popular repositories — organizing results…"),
    "recent": ("Loading…", "Fetching recently updated repositories — organizing…"),
}


class MainWindow(QMainWindow):
    def __init__(self, backend) -> None:
        super().__init__()
        self.setWindowTitle("ForgeX v1.0.0")
        self.resize(1440, 900)
        self.setMinimumSize(1120, 740)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.setAttribute(Qt.WA_TranslucentBackground, True)

        self.backend = backend
        self.current_repository: dict = {}
        self._repo_origin = 1  # nav row the repo page returns to (1 Discover, 2 Library)
        self.library = LibraryStore(self)
        self.search_history = SearchHistory(self)

        self.surface = AppSurface()
        outer = QVBoxLayout(self.surface)
        outer.setContentsMargins(2, 2, 2, 2)
        outer.setSpacing(0)
        # Theme FX layer: petals + bokeh behind the whole app (lowered in z-order).
        SakuraFx(self.surface, petals=14, bokeh=3)

        self.title_bar = TitleBar(self)
        outer.addWidget(self.title_bar)

        self.stack = QStackedWidget()
        self.stack.setObjectName("PageStack")
        outer.addWidget(self.stack, 1)
        self.setCentralWidget(self.surface)

        self.login_page = LoginPage()
        self.home_page = HomePage(library=self.library)
        self.search_page = SearchPage(history=self.search_history)
        self.library_page = LibraryPage(self.library)
        self.repository_page = RepositoryPage()
        self.install_page = InstallPage()
        self.settings_page = SettingsPage()

        self._shell = self._build_shell()
        self.stack.addWidget(self.login_page)
        self.stack.addWidget(self._shell)
        self.stack.setCurrentWidget(self.login_page)

        self.login_page.login_requested.connect(self._login)
        self.login_page.anonymous_requested.connect(self._anonymous)
        self.home_page.action_requested.connect(self._home_action)
        self.home_page.search_requested.connect(self._home_search)
        self.search_page.search_requested.connect(self.backend.search_repositories)
        self.backend.search_finished.connect(self._search_results)
        self.backend.repository_loaded.connect(self._open_single_result)
        self.backend.repository_readme_loaded.connect(self._apply_readme)
        self.backend.error_occurred.connect(self._show_error)
        self.search_page.repository_selected.connect(self._open_repository)
        self.library_page.repository_selected.connect(
            lambda repo: self._open_repository(repo, origin=2)
        )
        self.repository_page.back_requested.connect(self._back_from_repository)
        self.repository_page.install_requested.connect(self._start_install)
        self.backend.install_progress.connect(self.install_page.update_progress)
        self.backend.install_finished.connect(self.install_page.finish)
        self.install_page.cancel_requested.connect(self._cancel_install)
        self.backend.status_changed.connect(self._set_status)

        self.settings_page.update_check_requested.connect(self._request_update_check)
        update_checked = getattr(self.backend, "update_checked", None)
        if update_checked is not None and hasattr(update_checked, "connect"):
            update_checked.connect(self.settings_page.finish_update_check)

        self.search_page.search_bar.input.setToolTip("Search  (Ctrl+K)")
        self.home_page.search_bar.input.setToolTip("Search  (Ctrl+K)")
        self._install_shortcuts()
        self.login_page.play_entrance()

    # ── shell ──────────────────────────────────────────────────────────────
    def _build_shell(self) -> QWidget:
        shell = QWidget()
        layout = QHBoxLayout(shell)
        layout.setContentsMargins(18, 6, 18, 16)
        layout.setSpacing(14)

        self.nav = NavDock()
        self.nav.currentRowChanged.connect(self._navigate)
        layout.addWidget(self.nav)

        content = QVBoxLayout()
        content.setSpacing(8)
        content.addLayout(self._build_topbar())

        self.content_stack = QStackedWidget()
        self.content_stack.setObjectName("ContentStack")
        for page in (
            self.home_page,
            self.search_page,
            self.library_page,
            self.repository_page,
            self.install_page,
            self.settings_page,
        ):
            self.content_stack.addWidget(page)
        content.addWidget(self.content_stack, 1)
        layout.addLayout(content, 1)
        return shell

    def _build_topbar(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setContentsMargins(6, 2, 6, 0)
        row.setSpacing(12)

        self.crumb = QLabel(_CRUMBS[0])
        self.crumb.setObjectName("Crumb")
        set_tracking(self.crumb, 1.6)
        row.addWidget(self.crumb)
        row.addStretch(1)

        pill = QFrame()
        pill.setObjectName("StatusPill")
        pill_row = QHBoxLayout(pill)
        pill_row.setContentsMargins(12, 6, 14, 6)
        pill_row.setSpacing(8)
        dot = QLabel()
        dot.setObjectName("StatusDot")
        dot.setFixedSize(8, 8)
        pill_row.addWidget(dot)
        self.connection = QLabel("Waiting for connection")
        self.connection.setObjectName("ConnectionBar")
        pill_row.addWidget(self.connection)
        row.addWidget(pill)
        return row

    # ── auth ───────────────────────────────────────────────────────────────
    def _login(self, username: str, token: str) -> None:
        self.backend.login(username, token)
        self._enter_app()

    def _anonymous(self) -> None:
        self.backend.continue_anonymous()
        self._enter_app()

    def _enter_app(self) -> None:
        self.stack.setCurrentWidget(self._shell)
        self.nav.setCurrentRow(0)
        self.home_page.welcome.setText(f"Welcome back, {self.backend.username}!")
        self.home_page.play_entrance()

    def _set_status(self, text: str) -> None:
        self.connection.setText(self._clean(text))
        reveal(self.connection, duration=tk.DUR)

    @staticmethod
    def _clean(message: str) -> str:
        cleaned = str(message)
        for tag in ("[red]", "[/red]", "[green]", "[/green]"):
            cleaned = cleaned.replace(tag, "")
        return cleaned.strip()

    # ── navigation ─────────────────────────────────────────────────────────
    def _navigate(self, row: int) -> None:
        if row != 1:
            # Leaving Discover drops whatever was typed, so the next visit is clean.
            self.search_page.clear_query()
        if row == 0:
            self._show_page(self.home_page)
        elif row == 1:
            self._show_page(self.search_page)
        elif row == 2:
            self._show_page(self.library_page)
        elif row == 3:
            self._show_page(self.settings_page)
            self.settings_page.navigation.setCurrentRow(0)
        if 0 <= row < len(_CRUMBS):
            self.crumb.setText(_CRUMBS[row])

    def _show_page(self, page: QWidget) -> None:
        if self.content_stack.currentWidget() is not page:
            self.content_stack.setCurrentWidget(page)
            reveal(page, duration=tk.DUR_SLOW)

    def _home_action(self, action: str) -> None:
        if action == "settings":
            self.nav.setCurrentRow(3)
            return
        if action == "library":
            self.nav.setCurrentRow(2)
            return
        self.nav.setCurrentRow(1)
        loading = _FEED_LOADING.get(action)
        if loading is not None:
            status, message = loading
            self.search_page.begin_loading(status, message)
            self.backend.home_actions(action)

    def _home_search(self, query: str) -> None:
        self.search_page.set_query(query)
        self.nav.setCurrentRow(1)
        self.search_page._search()

    def _search_results(self, repositories) -> None:
        self.search_page.set_results(repositories)
        self._show_page(self.search_page)

    def _show_error(self, message: str) -> None:
        ThemeDialog.show_alert(
            self,
            title="GitHub request failed",
            message=self._clean(message),
            tone="danger",
            button_text="Got it",
        )

    def _open_repository(self, repository: dict, origin: int = 1) -> None:
        self.current_repository = repository
        self.readme = ""
        self._repo_origin = 2 if origin == 2 else 1
        self.library.record_viewed(repository)
        # Back returns to the list the repo was picked from, with its contents
        # intact (the search page is never rebuilt on the way back).
        self.repository_page.set_back_label(
            "Back to library" if self._repo_origin == 2 else "Back to results"
        )
        # Show the details immediately; the README arrives from the worker
        # thread through ``repository_readme_loaded`` instead of blocking here.
        self.repository_page.set_repository(repository, None)
        self.crumb.setText("REPOSITORY")
        self._show_page(self.repository_page)
        self.backend.load_repository(repository)

    def _open_single_result(self, repository: dict) -> None:
        """A direct owner/repo lookup: show it as the one search result, then open it."""
        self.search_page.set_results([repository])
        self._open_repository(repository, origin=1)

    def _back_from_repository(self) -> None:
        """Leave the repo page for the results list it was opened from."""
        row = self._repo_origin
        page = self.library_page if row == 2 else self.search_page
        if self.nav.currentRow() == row:
            self._show_page(page)
            self.crumb.setText(_CRUMBS[row])
        else:
            self.nav.setCurrentRow(row)

    def _apply_readme(self, repository: dict, readme: str) -> None:
        if repository.get("full_name") != self.current_repository.get("full_name"):
            return  # a newer repository was opened while this one was loading
        self.readme = readme
        self.repository_page.set_readme(readme)
        if readme:
            self.home_page.note_readme_loaded()

    # ── installation ───────────────────────────────────────────────────────
    def _start_install(self, repository: dict) -> None:
        self.current_repository = repository
        self.library.record_installed(repository)
        self.install_page.begin(repository)
        self.crumb.setText("INSTALL")
        self._show_page(self.install_page)
        self.backend.install_repository(repository)

    def _cancel_install(self) -> None:
        timer = self.backend._demo_install_timer
        if timer:
            timer.stop()
        self.install_page.finish(False, "Installation cancelled by user.")

    def _request_update_check(self) -> None:
        """Settings → Updates → 'Check for updates' (backend hook is optional)."""
        self.settings_page.begin_update_check()
        checker = getattr(self.backend, "check_for_updates", None)
        if callable(checker):
            checker()
            return
        QTimer.singleShot(
            400,
            lambda: self.settings_page.finish_update_check(
                False, "Update checks aren’t connected to the backend yet."
            ),
        )

    # ── keyboard shortcuts ────────────────────────────────────────────────
    def _install_shortcuts(self) -> None:
        for combo in ("Ctrl+K", "Ctrl+F"):
            shortcut = QShortcut(QKeySequence(combo), self)
            shortcut.activated.connect(self._focus_search)
        for index in range(len(_CRUMBS)):
            shortcut = QShortcut(QKeySequence(f"Ctrl+{index + 1}"), self)
            shortcut.activated.connect(lambda row=index: self._shortcut_navigate(row))

    def _shortcut_navigate(self, row: int) -> None:
        if self.stack.currentWidget() is not self._shell:
            return
        self.nav.setCurrentRow(row)

    def _focus_search(self) -> None:
        if self.stack.currentWidget() is not self._shell:
            return
        self.nav.setCurrentRow(1)
        self.search_page.search_bar.setFocus()

    def changeEvent(self, event) -> None:  # noqa: N802
        if event.type() == QEvent.WindowStateChange:
            self.surface.set_corner_radius(0 if self.isMaximized() else tk.R_LG)
        super().changeEvent(event)

    def closeEvent(self, event) -> None:  # noqa: N802
        backend = self.backend
        if hasattr(backend, "shutdown"):
            backend.shutdown()
        super().closeEvent(event)
