"""Auth split screen — themed bloom panel + credential card (auth-split)."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from ..theme import tokens as tk
from ..widgets import icons
from ..widgets.controls import PressButton
from ..widgets.dialog import ThemeDialog
from ..widgets.fx import SakuraFx
from ..widgets.glow import apply_glow
from ..widgets.motion import stagger
from ..widgets.surface import (
    IconBadge,
    Kicker,
    OrDivider,
    set_tracking,
    style_placeholder,
)


class LoginPage(QWidget):
    login_requested = Signal(str, str)
    anonymous_requested = Signal()

    _PANEL_WIDTH = 456
    _PANEL_FRAME = 4  # 1.5 px QSS frame resolves to a 2 px inset per side

    def __init__(self) -> None:
        super().__init__()
        root = QHBoxLayout(self)
        root.setContentsMargins(28, 18, 28, 26)
        root.setSpacing(24)
        self._hero = self._build_hero()
        self._form_wrap = self._build_form()
        root.addWidget(self._hero, 11)
        root.addWidget(self._form_wrap, 9)

    def play_entrance(self) -> None:
        """Staggered fade-in for the hero panel and the credential card."""
        stagger([self._hero, self._form_panel], duration=tk.DUR_SLOW)

    # ── art panel ──────────────────────────────────────────────────────────
    def _build_hero(self) -> QFrame:
        hero = QFrame()
        hero.setObjectName("LoginHero")
        SakuraFx(hero, petals=22, bokeh=6, clip_radius=tk.R_LG)

        layout = QVBoxLayout(hero)
        layout.setContentsMargins(40, 36, 40, 34)
        layout.setSpacing(10)
        layout.addWidget(Kicker("ForgeX · 夜桜"))
        layout.addSpacing(16)

        layout.addWidget(IconBadge("sparkle", "grad", 72, 22))
        name = QLabel("ForgeX")
        name.setObjectName("HeroName")
        layout.addWidget(name)
        tagline = QLabel("AUTOMATED REPOSITORY INSTALLER")
        tagline.setObjectName("HeroTagline")
        set_tracking(tagline, 2.0)
        layout.addWidget(tagline)
        sub = QLabel("Search  ·  Inspect  ·  Install")
        sub.setObjectName("HeroSub")
        layout.addWidget(sub)
        layout.addStretch(1)

        plate = QFrame()
        plate.setObjectName("QuotePlate")
        plate_layout = QVBoxLayout(plate)
        plate_layout.setContentsMargins(20, 16, 20, 16)
        plate_layout.setSpacing(6)
        quote = QLabel(
            "“Petals over neon — bring any repository home before the rain lifts.”"
        )
        quote.setObjectName("QuoteText")
        quote.setWordWrap(True)
        plate_layout.addWidget(quote)
        by = QLabel("— WITHERING STUDIOS")
        by.setObjectName("QuoteBy")
        set_tracking(by, 1.2)
        plate_layout.addWidget(by)
        layout.addWidget(plate)
        return hero

    # ── form ───────────────────────────────────────────────────────────────
    def _build_form(self) -> QWidget:
        wrap = QWidget()
        wrap_layout = QVBoxLayout(wrap)
        wrap_layout.setContentsMargins(0, 0, 0, 0)
        wrap_layout.addStretch(1)

        panel = QFrame()
        panel.setObjectName("LoginPanel")
        panel.setFixedWidth(self._PANEL_WIDTH)
        form = QVBoxLayout(panel)
        form.setContentsMargins(32, 30, 32, 28)
        form.setSpacing(12)

        form.addWidget(Kicker("Sign in"))
        heading = QLabel("Welcome back")
        heading.setObjectName("PageHeading")
        form.addWidget(heading)
        caption = QLabel(
            "Link your GitHub account to lift the rate limits, or continue anonymously."
        )
        caption.setObjectName("MutedText")
        caption.setWordWrap(True)
        form.addWidget(caption)
        form.addSpacing(4)

        self.username = QLineEdit()
        self.username.setPlaceholderText("octocat")
        style_placeholder(self.username)

        self.token = QLineEdit()
        self.token.setEchoMode(QLineEdit.Password)
        self.token.setPlaceholderText("ghp_… personal access token")
        style_placeholder(self.token)

        self.reveal_token = PressButton("SHOW", self, object_name="TextButton", min_height=26)
        self.reveal_token.setCheckable(True)
        self.reveal_token.setToolTip("Show token")
        self.reveal_token.toggled.connect(self._toggle_token)

        form.addWidget(self._field("GitHub username", self.username))
        form.addWidget(self._field("Personal access token", self.token, self.reveal_token))

        self.remember = QCheckBox("Remember session on this device")
        self.remember.setChecked(True)
        form.addWidget(self.remember)

        login = PressButton(
            "Log in",
            self,
            object_name="PrimaryButton",
            icon=icons.make_icon("arrow-right", tk.ACC_INK, 18),
            min_height=50,
        )
        login.clicked.connect(self._login)
        apply_glow(login, tk.ACC, 30, 120)
        form.addSpacing(4)
        form.addWidget(login)

        form.addWidget(OrDivider("OR CONTINUE WITHOUT AN ACCOUNT"))

        anonymous = PressButton(
            "Continue anonymously",
            self,
            object_name="SecondaryButton",
            icon=icons.make_icon("globe", tk.INK, 18),
            min_height=48,
        )
        anonymous.clicked.connect(self._anonymous)
        form.addWidget(anonymous)

        note = QLabel(
            "Public repositories stay open without an account. Anonymous calls share "
            "GitHub’s stricter rate limit, and the token is kept for this session only."
        )
        note.setObjectName("HintText")
        note.setWordWrap(True)
        form.addWidget(note)

        self.setTabOrder(self.username, self.token)
        self.setTabOrder(self.token, self.reveal_token)
        self.setTabOrder(self.reveal_token, self.remember)
        self.setTabOrder(self.remember, login)
        self.setTabOrder(login, anonymous)

        # Wrapped labels make the layout height-for-width; the outer layout
        # only asks for the plain sizeHint, so pin the resolved height. Without
        # this it squeezes the field holders and Qt clips the inputs' bottoms.
        panel.setMinimumHeight(self._panel_height(form))

        self._form_panel = panel
        wrap_layout.addWidget(panel, 0, Qt.AlignHCenter)
        wrap_layout.addStretch(1)
        return wrap

    @classmethod
    def _panel_height(cls, form: QVBoxLayout) -> int:
        """Exact height the fixed-width form needs, wrapped labels included."""
        margins = form.contentsMargins()
        text_width = (
            cls._PANEL_WIDTH - cls._PANEL_FRAME - margins.left() - margins.right()
        )
        total = margins.top() + margins.bottom() + cls._PANEL_FRAME
        total += form.spacing() * max(0, form.count() - 1)
        for index in range(form.count()):
            item = form.itemAt(index)
            widget = item.widget()
            if isinstance(widget, QLabel) and widget.wordWrap():
                total += widget.heightForWidth(text_width)
            else:
                total += item.sizeHint().height()
        return total

    def _field(self, label_text: str, editor: QLineEdit, trailing: QWidget | None = None) -> QWidget:
        holder = QWidget()
        holder.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
        column = QVBoxLayout(holder)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(8)
        label_row = QHBoxLayout()
        label_row.setContentsMargins(0, 0, 0, 0)
        label_row.setSpacing(8)
        label = QLabel(label_text.upper())
        label.setObjectName("FormLabel")
        set_tracking(label, 1.2)
        label_row.addWidget(label)
        label_row.addStretch(1)
        if trailing is not None:
            label_row.addWidget(trailing)
        column.addLayout(label_row)
        column.addWidget(editor)
        return holder

    # ── behaviour ──────────────────────────────────────────────────────────
    def _toggle_token(self, checked: bool) -> None:
        self.token.setEchoMode(QLineEdit.Normal if checked else QLineEdit.Password)
        self.reveal_token.setText("HIDE" if checked else "SHOW")
        self.reveal_token.setToolTip("Hide token" if checked else "Show token")

    def _login(self) -> None:
        username = self.username.text().strip()
        token = self.token.text().strip()
        if not username or not token:
            ThemeDialog.show_alert(
                self,
                title="Credentials required",
                message=(
                    "Enter both your GitHub username and personal access token, "
                    "or continue anonymously."
                ),
                tone="warn",
                icon_name="lock",
            )
            return
        self.login_requested.emit(username, token)

    def _anonymous(self) -> None:
        confirmed = ThemeDialog.ask(
            self,
            title="Continue without GitHub?",
            message=(
                "ForgeX can still search public repositories, but unauthenticated "
                "requests have stricter API limits and may be temporarily restricted."
            ),
            details="You can connect your GitHub account later.",
            tone="warn",
            confirm_text="Continue",
            cancel_text="Go Back",
            icon_name="globe",
        )
        if confirmed:
            self.anonymous_requested.emit()
