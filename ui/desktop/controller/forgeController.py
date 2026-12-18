"""Controller — single seam between the Qt shell and the core engine.

Every GitHub call (search, popular list, README fetch) is dispatched to a
background worker pool (:mod:`.workers`) so the Qt event loop — and with it
the window — never freezes while a request is in flight. Results come back
to the UI thread through Qt signals.
"""
from __future__ import annotations

from PySide6.QtCore import QObject, QThreadPool, Signal, Slot

from .workers import Worker, WorkerBus

_SEARCH = "search"
_POPULAR = "popular"
_README = "readme"


class ForgeXController(QObject):
    search_finished = Signal(list)
    repository_loaded = Signal(dict)
    repository_readme_loaded = Signal(dict, str)
    install_progress = Signal(int, str)
    install_finished = Signal(bool, str)
    status_changed = Signal(str)
    error_occurred = Signal(str)

    def __init__(self, parent=None, engine=None, context=None):
        super().__init__(parent)

        self.engine = engine
        self.context = context

        self.authenticated = False
        self.username = ""
        self._demo_install_timer = None

        # Single worker thread: GitHub requests run in order (so the fetcher's
        # last_error and session headers never race) while the UI stays free.
        self._pool = QThreadPool(self)
        self._pool.setMaxThreadCount(1)
        self._bus = WorkerBus(self)
        self._bus.job_done.connect(self._on_job_done)
        self._bus.job_failed.connect(self._on_job_failed)

        # Monotonic serials let us drop results of superseded requests.
        self._search_serial = 0
        self._readme_serial = 0
        self._readme_repository: dict = {}

    # ── auth ───────────────────────────────────────────────────────────────
    def login(self, username: str, token: str) -> None:
        """Store GitHub credentials for subsequent API requests."""
        self.authenticated = bool(username.strip() and token.strip())
        self.username = username.strip() if self.authenticated else "Anonymous"
        self.engine.fetcher.set_token(token.strip() if self.authenticated else None)
        self.status_changed.emit("Connected to GitHub" if self.authenticated else "Anonymous access")

    def continue_anonymous(self) -> None:
        self.authenticated = False
        self.username = "Anonymous"
        self.engine.fetcher.set_token(None)
        self.status_changed.emit("Anonymous access · rate limits apply")

    # ── search (background) ────────────────────────────────────────────────
    def search_repositories(self, query: str) -> None:
        """Run ``engine.handler(query)`` on a worker; results arrive via signals."""
        self._search_serial += 1
        serial = self._search_serial

        def job():
            return self.engine.handler(query), self.engine.last_error

        self._pool.start(Worker(self._bus, _SEARCH, serial, job))

    def home_actions(self, action: str) -> None:
        if action != "popular":
            # No engine feed for this tile yet (e.g. "recent") — answer right
            # away so the Discover rail stops showing the loading skeleton.
            self.search_finished.emit([])
            return
        self._search_serial += 1
        serial = self._search_serial

        def job():
            return self.engine.popular_repositories(), self.engine.last_error

        self._pool.start(Worker(self._bus, _POPULAR, serial, job))

    # ── repository README (background) ─────────────────────────────────────
    def load_repository(self, repository: dict) -> None:
        """Fetch the README on a worker; delivered via ``repository_readme_loaded``."""
        repository = repository or {}
        self._readme_serial += 1
        serial = self._readme_serial
        self._readme_repository = repository

        def job():
            readme = self.engine.individual_repo_handler(repository)
            return readme, self.engine.last_error

        self._pool.start(Worker(self._bus, _README, serial, job))

    def install_repository(self, repository: dict) -> None:
        """Demo progress only. Replace with the real installer worker."""
        pass

    def shutdown(self) -> None:
        """Drop queued work and wait briefly for an in-flight request at exit."""
        self._pool.clear()
        self._pool.waitForDone(2000)

    # ── worker results (always delivered on the UI thread) ─────────────────
    @Slot(str, int, object)
    def _on_job_done(self, kind: str, serial: int, payload) -> None:
        if kind == _README:
            self._finish_readme(serial, payload)
            return
        if serial != self._search_serial:
            return  # a newer search superseded this one
        results, error = payload
        if error:
            self.error_occurred.emit(error)
        if kind == _POPULAR:
            self.search_finished.emit(results if isinstance(results, list) else [])
            return
        if isinstance(results, dict):
            if results:
                self.repository_loaded.emit(results)
            else:
                self.search_finished.emit([])
        else:
            self.search_finished.emit(results if isinstance(results, list) else [])

    @Slot(str, int, str)
    def _on_job_failed(self, kind: str, serial: int, message: str) -> None:
        if kind == _README:
            if serial == self._readme_serial:
                self.error_occurred.emit(message)
                self.repository_readme_loaded.emit(self._readme_repository, "")
            return
        if serial != self._search_serial:
            return
        self.error_occurred.emit(message)
        self.search_finished.emit([])

    def _finish_readme(self, serial: int, payload) -> None:
        if serial != self._readme_serial:
            return
        readme, error = payload
        if error:
            self.error_occurred.emit(error)
        self.repository_readme_loaded.emit(
            self._readme_repository,
            readme if isinstance(readme, str) else "",
        )
