"""Installation workspace — hero percentage, progress bar, live log console."""
from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, Qt, Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from ..theme import tokens as tk
from ..widgets import icons
from ..widgets.controls import PressButton
from ..widgets.surface import Card, Chip, Kicker, Rule, style_placeholder


class InstallPage(QWidget):
    cancel_requested = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.repository: dict = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(6, 4, 6, 6)
        root.setSpacing(14)

        header = QVBoxLayout()
        header.setSpacing(4)
        header.addWidget(Kicker("Installation · インストール"))
        self.heading = QLabel("Installation workspace")
        self.heading.setObjectName("PageHeading")
        header.addWidget(self.heading)
        root.addLayout(header)

        hero = Card(margins=(28, 22, 28, 24), spacing=14)
        hero_row = QHBoxLayout()
        hero_row.setSpacing(28)

        number_col = QVBoxLayout()
        number_col.setSpacing(0)
        percent_row = QHBoxLayout()
        percent_row.setSpacing(4)
        percent_row.setAlignment(Qt.AlignLeft | Qt.AlignBottom)
        self.percent = QLabel("0")
        self.percent.setObjectName("HeroNumber")
        percent_row.addWidget(self.percent)
        percent_sign = QLabel("%")
        percent_sign.setObjectName("HeroPercent")
        percent_row.addWidget(percent_sign, 0, Qt.AlignBottom)
        number_col.addLayout(percent_row)
        number_caption = QLabel("PACKAGE PROGRESS")
        number_caption.setObjectName("InfoLabel")
        number_col.addWidget(number_caption)
        hero_row.addLayout(number_col)

        status_col = QVBoxLayout()
        status_col.setSpacing(8)
        status_col.addStretch(1)
        self.status = QLabel("Ready to install")
        self.status.setObjectName("CardHeading")
        status_col.addWidget(self.status)
        self.stage = QLabel("Waiting for an installation task.")
        self.stage.setObjectName("MutedText")
        self.stage.setWordWrap(True)
        status_col.addWidget(self.stage)
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        status_col.addWidget(self.progress)

        # Glide the bar (and the hero number) to each new value instead of jumping.
        self._progress_animation = QPropertyAnimation(self.progress, b"value", self)
        self._progress_animation.setDuration(tk.DUR_SLOW)
        self._progress_animation.setEasingCurve(QEasingCurve.OutCubic)
        self._progress_animation.valueChanged.connect(self._on_progress_animated)
        status_col.addStretch(1)
        hero_row.addLayout(status_col, 1)

        self.cancel = PressButton(
            "Cancel installation",
            self,
            object_name="DangerButton",
            icon=icons.make_icon("x", tk.DANGER_SOFT, 16),
            icon_size=16,
            min_height=48,
        )
        self.cancel.clicked.connect(self.cancel_requested.emit)
        hero_row.addWidget(self.cancel, 0, Qt.AlignTop)
        hero.body.addLayout(hero_row)
        root.addWidget(hero)

        log_card = Card(margins=(20, 18, 20, 18), spacing=10)
        log_head = QHBoxLayout()
        log_head.setSpacing(10)
        log_head.addWidget(Kicker("Installation log"))
        log_head.addStretch(1)
        log_head.addWidget(Chip("STREAMING", "terminal"))
        log_card.body.addLayout(log_head)
        log_card.body.addWidget(Rule())

        self.logs = QTextEdit()
        self.logs.setObjectName("LogConsole")
        self.logs.setReadOnly(True)
        self.logs.setPlaceholderText("Installer output will stream here…")
        style_placeholder(self.logs)
        log_card.body.addWidget(self.logs, 1)
        root.addWidget(log_card, 1)

    # ── workflow API (unchanged signals and methods) ──────────────────────
    def begin(self, repo: dict) -> None:
        self.repository = repo or {}
        self.heading.setText(
            f"Installing {self.repository.get('name', 'repository')}…"
        )
        self.status.setText("Installation in progress")
        self._progress_animation.stop()
        self.progress.setValue(0)
        self.percent.setText("0")
        self.cancel.setEnabled(True)
        self.logs.clear()
        self.append_log("Starting installation workflow…")

    def update_progress(self, value: int, message: str) -> None:
        self._animate_progress(int(value))
        self.stage.setText(message)
        self.append_log(f"[{value:03d}%] {message}")

    def append_log(self, message: str) -> None:
        self.logs.append(message)

    def finish(self, success: bool, message: str) -> None:
        self.status.setText("Installation complete" if success else "Installation stopped")
        self.stage.setText(message)
        if success:
            self._animate_progress(100)
        self.cancel.setEnabled(False)
        self.append_log(message)

    def _animate_progress(self, target: int) -> None:
        target = max(0, min(100, int(target)))
        self._progress_animation.stop()
        self._progress_animation.setStartValue(self.progress.value())
        self._progress_animation.setEndValue(target)
        self._progress_animation.start()

    def _on_progress_animated(self, value) -> None:
        self.percent.setText(str(int(value)))
