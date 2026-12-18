"""Repository result row used by the Discover list."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from .surface import ElidedLabel, MetaItem


def compact_number(value) -> str:
    """1234 → 1.2k, 1500000 → 1.5m, otherwise the plain number."""
    try:
        number = int(value)
    except (TypeError, ValueError):
        return str(value)
    if number >= 1_000_000:
        return f"{number / 1_000_000:.1f}m"
    if number >= 1_000:
        return f"{number / 1_000:.1f}k"
    return str(number)


class RepoRow(QWidget):
    """Monogram + name/owner + elided description + star/fork/language meta."""

    def __init__(self, repo: dict, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        # Let every click fall through to the QListWidget item underneath.
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        root = QHBoxLayout(self)
        root.setContentsMargins(14, 12, 16, 12)
        root.setSpacing(14)

        name = repo.get("name") or "Unknown repository"
        monogram = QLabel(name[:2].upper())
        monogram.setObjectName("RepoMonogram")
        monogram.setFixedSize(44, 44)
        monogram.setAlignment(Qt.AlignCenter)
        root.addWidget(monogram, 0, Qt.AlignTop)

        column = QVBoxLayout()
        column.setSpacing(4)

        name_row = QHBoxLayout()
        name_row.setSpacing(10)
        name_label = QLabel(name)
        name_label.setObjectName("RepoName")
        name_row.addWidget(name_label)
        owner_label = QLabel(repo.get("full_name") or "")
        owner_label.setObjectName("RepoOwner")
        name_row.addWidget(owner_label)
        name_row.addStretch(1)
        column.addLayout(name_row)

        description = ElidedLabel(repo.get("description") or "No description provided.")
        description.setObjectName("RepoDesc")
        column.addWidget(description)

        meta_row = QHBoxLayout()
        meta_row.setSpacing(14)
        meta_row.addWidget(MetaItem("star", compact_number(repo.get("stars", 0))))
        meta_row.addWidget(MetaItem("fork", compact_number(repo.get("forks", 0))))
        meta_row.addWidget(MetaItem("code", repo.get("language") or "Unknown"))
        meta_row.addStretch(1)
        column.addLayout(meta_row)

        root.addLayout(column, 1)
