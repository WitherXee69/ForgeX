"""Recent search queries, persisted for the Discover quick-pick chips."""
from __future__ import annotations

import json

from PySide6.QtCore import QObject, QSettings, Signal

_KEY = "search/recent"
_LIMIT = 8

_ORG = "Withering Studios"
_APP = "ForgeX"


class SearchHistory(QObject):
    """Last few submitted queries, newest first (QSettings-backed)."""

    changed = Signal()

    def __init__(self, parent: QObject | None = None, settings: QSettings | None = None) -> None:
        super().__init__(parent)
        self._settings = settings or QSettings(_ORG, _APP)
        self._queries: list[str] = self._load()

    def recent(self) -> list[str]:
        return list(self._queries)

    def add(self, query: str) -> None:
        text = (query or "").strip()
        if not text:
            return
        if text in self._queries:
            self._queries.remove(text)
        self._queries.insert(0, text)
        del self._queries[_LIMIT:]
        self._save()
        self.changed.emit()

    # ── persistence ────────────────────────────────────────────────────────
    def _load(self) -> list[str]:
        raw = self._settings.value(_KEY, "")
        if not raw:
            return []
        try:
            data = json.loads(raw) if isinstance(raw, str) else raw
        except (TypeError, ValueError):
            return []
        if not isinstance(data, list):
            return []
        return [str(item).strip() for item in data if str(item).strip()][:_LIMIT]

    def _save(self) -> None:
        self._settings.setValue(_KEY, json.dumps(self._queries))
        self._settings.sync()
