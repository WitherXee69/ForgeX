"""Small list-row composites: activity feed and checklist steps."""
from __future__ import annotations

from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from .surface import IconBadge


class ActivityRow(QWidget):
    """Feed line: badge + text + mono timestamp."""

    def __init__(self, icon_name: str, text: str, timestamp: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(12)
        row.addWidget(IconBadge(icon_name, "pink", 30, 10))
        label = QLabel(text)
        label.setObjectName("ActivityLine")
        row.addWidget(label)
        row.addStretch(1)
        stamp = QLabel(timestamp)
        stamp.setObjectName("ActivityTime")
        row.addWidget(stamp)


class ChecklistRow(QWidget):
    """Getting-started step: aqua check badge when done, empty dot otherwise."""

    def __init__(self, title: str, caption: str = "", done: bool = False, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._row = QHBoxLayout(self)
        self._row.setContentsMargins(0, 0, 0, 0)
        self._row.setSpacing(12)
        self._marker: QWidget | None = None
        self._done: bool | None = None
        self.set_done(done)

        text_col = QVBoxLayout()
        text_col.setSpacing(1)
        title_label = QLabel(title)
        title_label.setObjectName("CheckTitle")
        text_col.addWidget(title_label)
        if caption:
            caption_label = QLabel(caption)
            caption_label.setObjectName("CheckCaption")
            caption_label.setWordWrap(True)
            text_col.addWidget(caption_label)
        self._row.addLayout(text_col, 1)

    def set_done(self, done: bool) -> None:
        """Swap the leading marker (aqua check badge vs. empty dot)."""
        done = bool(done)
        if done == self._done:
            return
        self._done = done
        if self._marker is not None:
            self._row.removeWidget(self._marker)
            self._marker.deleteLater()
            self._marker = None
        if done:
            marker: QWidget = IconBadge("check", "aqua", 26, 9)
        else:
            holder = QWidget()
            holder.setFixedSize(26, 26)
            holder_layout = QHBoxLayout(holder)
            holder_layout.setContentsMargins(3, 3, 3, 3)
            dot = QLabel()
            dot.setObjectName("StepDot")
            dot.setFixedSize(20, 20)
            holder_layout.addWidget(dot)
            marker = holder
        self._row.insertWidget(0, marker)
        self._marker = marker
