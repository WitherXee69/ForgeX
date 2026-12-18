"""Background worker plumbing for the Qt shell.

Blocking GitHub calls (search, popular list, README fetch) run on a
:class:`QThreadPool` worker so the Qt event loop — and with it the window —
never stalls. Results travel back through :class:`WorkerBus`, a QObject that
lives on the UI thread, so every connected slot runs on the UI thread.
"""
from __future__ import annotations

from typing import Any, Callable

from PySide6.QtCore import QObject, QRunnable, Signal


class WorkerBus(QObject):
    """One bus, owned by the controller (UI thread), for all worker results."""

    job_done = Signal(str, int, object)   # kind, serial, payload
    job_failed = Signal(str, int, str)    # kind, serial, message


class Worker(QRunnable):
    """Runs ``job()`` off the UI thread and reports the outcome on a bus."""

    def __init__(
        self,
        bus: WorkerBus,
        kind: str,
        serial: int,
        job: Callable[[], Any],
    ) -> None:
        super().__init__()
        self._bus = bus
        self._kind = kind
        self._serial = serial
        self._job = job

    def run(self) -> None:
        try:
            payload = self._job()
        except Exception as exc:  # noqa: BLE001 - any failure belongs to the UI
            message = str(exc).strip() or exc.__class__.__name__
            self._bus.job_failed.emit(self._kind, self._serial, message)
        else:
            self._bus.job_done.emit(self._kind, self._serial, payload)
