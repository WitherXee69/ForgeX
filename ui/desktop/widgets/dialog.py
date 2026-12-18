"""Themed modal dialogs — CYBER SAKURA skin for warnings and confirmations."""
from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, Qt
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from ..theme import tokens as tk
from .controls import PressButton
from .glow import apply_glow
from .surface import IconBadge, Kicker, Rule

# tone → (badge icon, badge tone, halo colour, kicker)
_TONES: dict[str, tuple[str, str, str, str]] = {
    "warn": ("info", "grad", tk.ACC, "Attention · 注意"),
    "danger": ("bolt", "pink", tk.DANGER, "Error · エラー"),
    "info": ("info", "aqua", tk.ACC_2, "Notice · 通知"),
}


class ThemeDialog(QDialog):
    """Frameless dialog card that matches the CYBER SAKURA shell."""

    _WIDTH = 468
    _BUTTON_HEIGHT = 48

    def __init__(
        self,
        parent: QWidget | None = None,
        *,
        tone: str = "warn",
        title: str = "",
        message: str = "",
        details: str = "",
        confirm_text: str = "Got it",
        cancel_text: str | None = None,
        icon_name: str | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("ThemeDialog")
        self.setWindowTitle(title or "ForgeX")
        self.setModal(True)
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground, True)

        icon, badge_tone, halo, kicker_text = _TONES.get(tone, _TONES["warn"])

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(0)

        panel = QFrame()
        panel.setObjectName("DialogPanel")
        panel.setFixedWidth(self._WIDTH)
        apply_glow(panel, halo, 38, 125)
        root.addWidget(panel)

        body = QVBoxLayout(panel)
        body.setContentsMargins(26, 22, 26, 22)
        body.setSpacing(12)

        header = QHBoxLayout()
        header.setSpacing(12)
        header.addWidget(
            IconBadge(icon_name or icon, badge_tone, 46, 14), 0, Qt.AlignTop
        )
        titles = QVBoxLayout()
        titles.setSpacing(2)
        titles.addWidget(Kicker(kicker_text))
        self.title_label = QLabel(title)
        self.title_label.setObjectName("DialogTitle")
        self.title_label.setWordWrap(True)
        titles.addWidget(self.title_label)
        header.addLayout(titles, 1)
        body.addLayout(header)

        self.message_label = QLabel(message)
        self.message_label.setObjectName("DialogMessage")
        self.message_label.setWordWrap(True)
        body.addWidget(self.message_label)

        self.details_label = QLabel(details)
        self.details_label.setObjectName("DialogDetails")
        self.details_label.setWordWrap(True)
        self.details_label.setVisible(bool(details))
        body.addWidget(self.details_label)

        body.addWidget(Rule())

        buttons = QHBoxLayout()
        buttons.setSpacing(10)
        buttons.addStretch(1)
        self.cancel_button: PressButton | None = None
        if cancel_text:
            self.cancel_button = PressButton(
                cancel_text,
                self,
                object_name="SecondaryButton",
                min_height=self._BUTTON_HEIGHT,
            )
            self.cancel_button.clicked.connect(self.reject)
            buttons.addWidget(self.cancel_button)

        self.confirm_button = PressButton(
            confirm_text,
            self,
            object_name="PrimaryButton",
            min_height=self._BUTTON_HEIGHT,
        )
        self.confirm_button.setDefault(True)
        self.confirm_button.setAutoDefault(True)
        self.confirm_button.clicked.connect(self.accept)
        buttons.addWidget(self.confirm_button)
        body.addLayout(buttons)

        self.adjustSize()

    # ── placement ──────────────────────────────────────────────────────────
    def showEvent(self, event) -> None:  # noqa: N802
        super().showEvent(event)
        self._center_on_parent()
        self._fade_in()

    def _fade_in(self) -> None:
        """Dialogs fade in with the same curve as the page reveals."""
        self.setWindowOpacity(0.0)
        animation = QPropertyAnimation(self, b"windowOpacity", self)
        animation.setDuration(tk.DUR)
        animation.setStartValue(0.0)
        animation.setEndValue(1.0)
        animation.setEasingCurve(QEasingCurve.OutCubic)
        self._opacity_animation = animation
        animation.start()

    def _center_on_parent(self) -> None:
        parent = self.parentWidget()
        if parent is None:
            return
        anchor = parent.window().geometry()
        self.move(anchor.center() - self.rect().center())

    # ── convenience constructors ───────────────────────────────────────────
    @classmethod
    def show_alert(
        cls,
        parent: QWidget | None,
        *,
        title: str,
        message: str,
        details: str = "",
        tone: str = "warn",
        button_text: str = "Got it",
        icon_name: str | None = None,
    ) -> None:
        """Themed replacement for ``QMessageBox.warning`` (single button)."""
        dialog = cls(
            parent,
            tone=tone,
            title=title,
            message=message,
            details=details,
            confirm_text=button_text,
            icon_name=icon_name,
        )
        dialog.exec()

    @classmethod
    def ask(
        cls,
        parent: QWidget | None,
        *,
        title: str,
        message: str,
        details: str = "",
        tone: str = "warn",
        confirm_text: str = "Continue",
        cancel_text: str = "Go Back",
        icon_name: str | None = None,
    ) -> bool:
        """Themed confirm dialog; returns True when the user confirms."""
        dialog = cls(
            parent,
            tone=tone,
            title=title,
            message=message,
            details=details,
            confirm_text=confirm_text,
            cancel_text=cancel_text,
            icon_name=icon_name,
        )
        return dialog.exec() == QDialog.Accepted
