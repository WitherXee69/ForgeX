"""Settings — left pill nav, form stack and brand plate (settings-sidebar)."""
from __future__ import annotations

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from ..theme import tokens as tk
from ..widgets import icons
from ..widgets.controls import PressButton
from ..widgets.motion import reveal
from ..widgets.surface import (
    Card,
    IconBadge,
    Kicker,
    Rule,
    set_tracking,
    style_placeholder,
)


class SettingsPage(QWidget):
    update_check_requested = Signal()

    def __init__(self) -> None:
        super().__init__()
        root = QVBoxLayout(self)
        root.setContentsMargins(6, 4, 6, 6)
        root.setSpacing(14)

        header = QVBoxLayout()
        header.setSpacing(4)
        header.addWidget(Kicker("Settings · 設定"))
        title = QLabel("Settings")
        title.setObjectName("PageHeading")
        header.addWidget(title)
        subtitle = QLabel("Configure ForgeX to fit the way you work.")
        subtitle.setObjectName("PageSubtitle")
        header.addWidget(subtitle)
        root.addLayout(header)

        body = QHBoxLayout()
        body.setSpacing(16)

        nav_card = Card(margins=(10, 10, 10, 10), spacing=8)
        nav_card.setFixedWidth(240)
        self.navigation = QListWidget()
        self.navigation.setObjectName("SettingsNavigation")
        self.navigation.setIconSize(QSize(18, 18))
        self.navigation.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        for icon_name, label in (
            ("sliders", "General"),
            ("sparkle", "Appearance"),
            ("globe", "Network"),
            ("refresh", "Updates"),
            ("info", "About"),
        ):
            item = QListWidgetItem(label)
            item.setIcon(
                icons.make_icon(
                    icon_name,
                    tk.MUTE,
                    18,
                    hover_color=tk.ACC,
                    selected_color=tk.ACC_INK,
                )
            )
            self.navigation.addItem(item)
        nav_card.body.addWidget(self.navigation, 1)
        nav_card.body.addWidget(self._brand_plate())
        body.addWidget(nav_card)

        # Every tab gets its own scroll area, so only a tab whose content is
        # taller than the pane (e.g. Network) actually scrolls.
        self.tabs = QStackedWidget()
        self.tabs.setObjectName("SettingsStack")
        self.tabs.addWidget(self._scrollable(self._general_page()))
        self.tabs.addWidget(self._scrollable(self._appearance_page()))
        self.tabs.addWidget(self._scrollable(self._network_page()))
        self.tabs.addWidget(self._scrollable(self._updates_page()))
        self.tabs.addWidget(self._scrollable(self._about_page()))
        body.addWidget(self.tabs, 1)
        root.addLayout(body, 1)

        self.update_available = False
        self.navigation.currentRowChanged.connect(self._show_tab)
        self.navigation.setCurrentRow(0)

    @staticmethod
    def _scrollable(page: QWidget) -> QScrollArea:
        """Wrap one tab page so it scrolls only when it overflows the pane."""
        scroll = QScrollArea()
        scroll.setObjectName("PageScroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setWidget(page)
        return scroll

    def _show_tab(self, index: int) -> None:
        self.tabs.setCurrentIndex(index)
        container = self.tabs.currentWidget()
        page = container.widget() if isinstance(container, QScrollArea) else container
        reveal(page, duration=tk.DUR)

    # ── shared scaffolding ─────────────────────────────────────────────────
    def _section(self, heading: str, description: str) -> tuple[Card, QVBoxLayout]:
        card = Card(margins=(28, 24, 28, 24), spacing=10)
        title = QLabel(heading)
        title.setObjectName("CardHeading")
        card.body.addWidget(title)
        subtitle = QLabel(description)
        subtitle.setObjectName("MutedText")
        subtitle.setWordWrap(True)
        card.body.addWidget(subtitle)
        card.body.addSpacing(6)
        card.body.addWidget(Rule())
        card.body.addSpacing(10)
        return card, card.body

    def _form(self) -> QFormLayout:
        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        form.setHorizontalSpacing(28)
        form.setVerticalSpacing(20)
        form.setFieldGrowthPolicy(QFormLayout.ExpandingFieldsGrow)
        return form

    def _form_label(self, text: str) -> QLabel:
        label = QLabel(text)
        label.setObjectName("FormLabel")
        label.setMinimumWidth(104)
        set_tracking(label, 1.0)
        return label

    def _brand_plate(self) -> QFrame:
        """Compact brand plate pinned under the settings nav (settings-sidebar)."""
        plate = QFrame()
        plate.setObjectName("SettingsBrandPanel")
        layout = QVBoxLayout(plate)
        layout.setContentsMargins(12, 14, 12, 12)
        layout.setSpacing(4)
        layout.addWidget(IconBadge("sparkle", "grad", 40, 12), 0, Qt.AlignHCenter)
        name = QLabel("ForgeX")
        name.setObjectName("SettingsBrandName")
        name.setAlignment(Qt.AlignCenter)
        layout.addWidget(name)
        version = QLabel("VERSION  1.0.0")
        version.setObjectName("SettingsBrandVersion")
        version.setAlignment(Qt.AlignCenter)
        set_tracking(version, 1.2)
        layout.addWidget(version)
        quote = QLabel("Build. Install. Evolve.")
        quote.setObjectName("SettingsBrandQuote")
        quote.setAlignment(Qt.AlignCenter)
        quote.setWordWrap(True)
        layout.addWidget(quote)
        by = QLabel("By WitherXee69")
        by.setObjectName("HintText")
        by.setAlignment(Qt.AlignCenter)
        layout.addWidget(by)
        return plate

    # ── pages ──────────────────────────────────────────────────────────────
    def _general_page(self) -> Card:
        card, layout = self._section(
            "General settings",
            "Manage ForgeX startup behaviour and installation preferences.",
        )
        form = self._form()

        self.auto_update = QCheckBox("Check for updates when ForgeX starts")
        self.auto_update.setChecked(True)
        form.addRow(self._form_label("STARTUP"), self.auto_update)

        self.install_dir = QLineEdit("~/ForgeX/Installs")
        self.install_dir.setMinimumHeight(48)
        browse = QPushButton("BROWSE")
        browse.setObjectName("SecondaryButton")
        browse.setMinimumHeight(48)
        browse.clicked.connect(self._browse_directory)
        directory_row = QWidget()
        directory_layout = QHBoxLayout(directory_row)
        directory_layout.setContentsMargins(0, 0, 0, 0)
        directory_layout.setSpacing(10)
        directory_layout.addWidget(self.install_dir, 1)
        directory_layout.addWidget(browse)
        form.addRow(self._form_label("INSTALL DIRECTORY"), directory_row)

        layout.addLayout(form)
        layout.addStretch(1)
        return card

    def _appearance_page(self) -> Card:
        card, layout = self._section(
            "Appearance",
            "Tune the visual presentation of your ForgeX workspace.",
        )
        form = self._form()
        self.theme = QComboBox()
        self.theme.addItems(["Cyber Sakura (Theme Pack 150 · hue 340)"])
        self.theme.setMinimumHeight(46)
        self.motion = QCheckBox("Enable subtle interface animations")
        self.motion.setChecked(True)
        form.addRow(self._form_label("COLOR THEME"), self.theme)
        form.addRow(self._form_label("MOTION"), self.motion)
        layout.addLayout(form)
        layout.addStretch(1)
        return card

    def _network_page(self) -> QWidget:
        page = QWidget()
        column = QVBoxLayout(page)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(14)
        column.addWidget(self._connection_card())
        column.addWidget(self._proxy_card())
        column.addWidget(self._tls_card())
        column.addStretch(1)
        return page

    def _connection_card(self) -> Card:
        card, layout = self._section(
            "GitHub connection",
            "Where ForgeX sends requests and how long it waits for an answer.",
        )
        form = self._form()
        api = QLabel("https://api.github.com")
        api.setObjectName("InfoMono")
        form.addRow(self._form_label("API ENDPOINT"), api)

        self.request_timeout = QComboBox()
        self.request_timeout.addItems(
            ["10 seconds", "15 seconds (default)", "30 seconds", "60 seconds"]
        )
        self.request_timeout.setCurrentIndex(1)
        self.request_timeout.setMinimumHeight(46)
        form.addRow(self._form_label("REQUEST TIMEOUT"), self.request_timeout)
        layout.addLayout(form)
        return card

    def _proxy_card(self) -> Card:
        card, layout = self._section(
            "Proxy",
            "Route GitHub traffic through a proxy server when your network requires one. "
            "Leave a field empty to fall back to the system setting.",
        )
        form = self._form()

        self.proxy_enabled = QCheckBox("Route requests through a proxy server")
        self.proxy_enabled.toggled.connect(self._sync_proxy_fields)
        form.addRow(self._form_label("USE PROXY"), self.proxy_enabled)

        self.http_proxy = self._proxy_field("http://127.0.0.1:8080")
        self.https_proxy = self._proxy_field("https://127.0.0.1:8443")
        self.no_proxy = self._proxy_field("localhost, 127.0.0.1, *.local")
        self.proxy_username = self._proxy_field("Proxy username")
        self.proxy_password = self._proxy_field("Proxy password", password=True)

        form.addRow(self._form_label("HTTP PROXY"), self.http_proxy)
        form.addRow(self._form_label("HTTPS PROXY"), self.https_proxy)
        form.addRow(self._form_label("NO PROXY FOR"), self.no_proxy)
        form.addRow(self._form_label("PROXY USERNAME"), self.proxy_username)
        form.addRow(self._form_label("PROXY PASSWORD"), self.proxy_password)
        layout.addLayout(form)
        self._sync_proxy_fields(False)
        return card

    def _tls_card(self) -> Card:
        card, layout = self._section(
            "TLS & certificates",
            "Control how ForgeX validates HTTPS connections to GitHub.",
        )
        form = self._form()

        self.verify_ssl = QCheckBox("Verify SSL certificates")
        self.verify_ssl.setChecked(True)
        form.addRow(self._form_label("VERIFICATION"), self.verify_ssl)

        self.ca_bundle = QLineEdit()
        self.ca_bundle.setMinimumHeight(48)
        self.ca_bundle.setPlaceholderText("System trust store — or pick a PEM bundle")
        style_placeholder(self.ca_bundle)
        browse = QPushButton("BROWSE")
        browse.setObjectName("SecondaryButton")
        browse.setMinimumHeight(48)
        browse.clicked.connect(self._browse_ca_bundle)
        bundle_row = QWidget()
        bundle_layout = QHBoxLayout(bundle_row)
        bundle_layout.setContentsMargins(0, 0, 0, 0)
        bundle_layout.setSpacing(10)
        bundle_layout.addWidget(self.ca_bundle, 1)
        bundle_layout.addWidget(browse)
        form.addRow(self._form_label("CA BUNDLE"), bundle_row)
        layout.addLayout(form)
        return card

    def _proxy_field(self, placeholder: str, password: bool = False) -> QLineEdit:
        field = QLineEdit()
        field.setMinimumHeight(48)
        field.setPlaceholderText(placeholder)
        if password:
            field.setEchoMode(QLineEdit.Password)
        style_placeholder(field)
        return field

    def _sync_proxy_fields(self, enabled: bool) -> None:
        for field in (
            self.http_proxy,
            self.https_proxy,
            self.no_proxy,
            self.proxy_username,
            self.proxy_password,
        ):
            field.setEnabled(enabled)

    def _updates_page(self) -> Card:
        card, layout = self._section(
            "Updates",
            "Choose how ForgeX checks for new releases.",
        )
        status = Card("InsetCard", margins=(18, 14, 18, 14), spacing=6)
        heading = QLabel("RELEASE CHANNEL")
        heading.setObjectName("InfoLabel")
        set_tracking(heading, 1.4)
        status.body.addWidget(heading)
        value = QLabel("Stable releases")
        value.setObjectName("InfoValue")
        status.body.addWidget(value)
        note = QLabel("Update checks will be connected to the ForgeX update service.")
        note.setObjectName("MutedText")
        note.setWordWrap(True)
        status.body.addWidget(note)
        layout.addWidget(status)

        check_row = QHBoxLayout()
        check_row.setSpacing(14)
        self.check_updates_button = PressButton(
            "Check for updates",
            self,
            object_name="PrimaryButton",
            icon=icons.make_icon("refresh", tk.ACC_INK, 18),
            min_height=48,
        )
        self.check_updates_button.clicked.connect(self._check_updates)
        check_row.addWidget(self.check_updates_button)
        self.update_status = QLabel("Not checked yet.")
        self.update_status.setObjectName("HintText")
        self.update_status.setWordWrap(True)
        check_row.addWidget(self.update_status, 1)
        layout.addLayout(check_row)
        layout.addStretch(1)
        return card

    def _about_page(self) -> Card:
        card, layout = self._section(
            "About ForgeX",
            "A companion for discovering and installing GitHub repositories.",
        )
        inset = Card("InsetCard", margins=(20, 16, 20, 16), spacing=8)
        name = QLabel("ForgeX  v1.0.0")
        name.setObjectName("DetailTitle")
        desc = QLabel(
            "Build. Install. Evolve.\n\nCreated by WitherXee69. UI styled with the CYBER SAKURA theme."
        )
        desc.setObjectName("MutedText")
        desc.setWordWrap(True)
        inset.body.addWidget(name)
        inset.body.addWidget(desc)
        layout.addWidget(inset)
        layout.addStretch(1)
        return card

    # ── actions ────────────────────────────────────────────────────────────
    def _browse_directory(self) -> None:
        directory = QFileDialog.getExistingDirectory(
            self, "Choose installation directory", self.install_dir.text()
        )
        if directory:
            self.install_dir.setText(directory)

    def _browse_ca_bundle(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Choose a CA certificate bundle",
            self.ca_bundle.text(),
            "PEM certificates (*.pem *.crt);;All files (*)",
        )
        if path:
            self.ca_bundle.setText(path)

    # ── updates (wired to the backend by the shell) ────────────────────────
    def _check_updates(self) -> None:
        self.update_check_requested.emit()

    def begin_update_check(self) -> None:
        self.check_updates_button.setEnabled(False)
        self.check_updates_button.setText("Checking…")
        self.update_status.setText("Asking the release feed for the latest version…")

    def finish_update_check(self, available: bool, message: str) -> None:
        self.update_available = bool(available)
        self.check_updates_button.setEnabled(True)
        self.check_updates_button.setText("Check for updates")
        fallback = "A newer ForgeX is available." if available else "ForgeX is up to date."
        self.update_status.setText(message or fallback)
