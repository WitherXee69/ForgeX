"""Library of repositories the user has opened or installed.

Frontend-only memory (persisted with QSettings) so Home's activity feed, the
getting-started checklist and the My Library page reflect real usage instead
of static sample rows.
"""
from __future__ import annotations

import json
import time

from PySide6.QtCore import QObject, QSettings, Signal

_KEY = "library/entries"
_LIMIT = 24

_ORG = "Withering Studios"
_APP = "ForgeX"


def relative_time(timestamp: float, now: float | None = None) -> str:
    """Compact age label: 'just now', '5 min ago', '2 h ago', '3 d ago'."""
    delta = max(0.0, (now if now is not None else time.time()) - float(timestamp))
    if delta < 60:
        return "just now"
    if delta < 3600:
        return f"{int(delta // 60)} min ago"
    if delta < 86400:
        return f"{int(delta // 3600)} h ago"
    return f"{int(delta // 86400)} d ago"


class LibraryStore(QObject):
    """Ordered entries ``{repo, action, when}`` — newest first, one per repo."""

    changed = Signal()

    def __init__(self, parent: QObject | None = None, settings: QSettings | None = None) -> None:
        super().__init__(parent)
        self._settings = settings or QSettings(_ORG, _APP)
        self._entries: list[dict] = self._load()

    # ── queries ────────────────────────────────────────────────────────────
    def entries(self) -> list[dict]:
        return list(self._entries)

    def latest(self, limit: int = 4) -> list[dict]:
        return self._entries[:limit]

    def has_viewed(self) -> bool:
        return any(entry.get("action") == "viewed" for entry in self._entries)

    def has_installed(self) -> bool:
        return any(entry.get("action") == "installed" for entry in self._entries)

    # ── mutations ──────────────────────────────────────────────────────────
    def record_viewed(self, repo: dict) -> None:
        self._record(repo, "viewed")

    def record_installed(self, repo: dict) -> None:
        self._record(repo, "installed")

    def clear(self) -> None:
        if not self._entries:
            return
        self._entries = []
        self._save()
        self.changed.emit()

    # ── internals ──────────────────────────────────────────────────────────
    @staticmethod
    def _key(repo: dict) -> str:
        return str(repo.get("full_name") or repo.get("name") or "")

    def _record(self, repo: dict, action: str) -> None:
        if not isinstance(repo, dict):
            return
        key = self._key(repo)
        if not key:
            return
        self._entries = [
            entry for entry in self._entries
            if self._key(entry.get("repo", {})) != key
        ]
        self._entries.insert(
            0, {"repo": dict(repo), "action": action, "when": time.time()}
        )
        del self._entries[_LIMIT:]
        self._save()
        self.changed.emit()

    def _load(self) -> list[dict]:
        raw = self._settings.value(_KEY, "")
        if not raw:
            return []
        try:
            data = json.loads(raw) if isinstance(raw, str) else raw
        except (TypeError, ValueError):
            return []
        if not isinstance(data, list):
            return []
        entries = [
            item for item in data
            if isinstance(item, dict) and isinstance(item.get("repo"), dict)
        ]
        return entries[:_LIMIT]

    def _save(self) -> None:
        self._settings.setValue(_KEY, json.dumps(self._entries, default=str))
        self._settings.sync()
