"""CYBER SAKURA desktop stylesheet, generated from :mod:`theme.tokens`.

The QSS template below only names tokens (``$ACC``, ``$R_LG``…), never raw
values, so re-branding stays a one-file change (AGENT-DESIGN-RULES.md §1).
"""
from __future__ import annotations

from string import Template

from . import tokens as tk


def _asset(name: str) -> str:
    return (tk.ICON_DIR / name).as_posix()


def _build_mapping() -> dict[str, str]:
    grad = f"qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {tk.ACC}, stop:1 {tk.ACC_2})"
    grad_hover = (
        "qlineargradient(x1:0, y1:0, x2:1, y2:1, "
        f"stop:0 {tk.ACC_SOFT}, stop:1 {tk.ACC_2_SOFT})"
    )
    grad_press = (
        "qlineargradient(x1:0, y1:0, x2:1, y2:1, "
        f"stop:0 {tk.ACC_PRESS}, stop:1 {tk.ACC_2_PRESS})"
    )
    grad_h = (
        "qlineargradient(x1:0, y1:0, x2:1, y2:0, "
        f"stop:0 {tk.ACC}, stop:1 {tk.ACC_2})"
    )
    tile_grad = (
        "qlineargradient(x1:0, y1:0, x2:1, y2:1, "
        f"stop:0 {tk.rgba(tk.ACC, 70)}, stop:0.5 {tk.rgba(tk.BLOOM, 150)}, "
        f"stop:1 {tk.rgba(tk.ACC_2, 56)})"
    )
    tile_grad_hover = (
        "qlineargradient(x1:0, y1:0, x2:1, y2:1, "
        f"stop:0 {tk.rgba(tk.ACC, 104)}, stop:0.5 {tk.rgba(tk.BLOOM, 190)}, "
        f"stop:1 {tk.rgba(tk.ACC_2, 90)})"
    )
    hero_bg = (
        "qradialgradient(cx:0.5, cy:0.16, radius:1.05, fx:0.5, fy:0.16, "
        f"stop:0 {tk.rgba(tk.BLOOM, 255)}, stop:0.58 {tk.rgba(tk.BLOOM, 110)}, "
        f"stop:1 {tk.BG_DEEP})"
    )
    brand_bg = (
        "qradialgradient(cx:0.5, cy:0.12, radius:1.0, fx:0.5, fy:0.12, "
        f"stop:0 {tk.rgba(tk.ACC, 64)}, stop:1 {tk.rgba(tk.PINK, 10)})"
    )
    return {
        # colours
        "INK": tk.INK,
        "MUTE": tk.MUTE,
        "ACC": tk.ACC,
        "ACC_SOFT": tk.ACC_SOFT,
        "ACC_PRESS": tk.ACC_PRESS,
        "ACC_2": tk.ACC_2,
        "ACC_2_SOFT": tk.ACC_2_SOFT,
        "ACC_2_PRESS": tk.ACC_2_PRESS,
        "ACC_INK": tk.ACC_INK,
        "LINE": tk.LINE,
        "LINE_SOFT": tk.LINE_SOFT,
        "LINE_FAINT": tk.LINE_FAINT,
        "BLOOM": tk.BLOOM,
        "BG": tk.BG,
        "BG_DEEP": tk.BG_DEEP,
        "SURF_SOLID": tk.SURF_SOLID,
        "SURF": tk.SURF,
        "SURF_2": tk.SURF_2,
        "SURF_HOVER": tk.SURF_HOVER,
        "SURF_GLASS": tk.SURF_GLASS,
        "DANGER": tk.DANGER,
        "DANGER_SOFT": tk.DANGER_SOFT,
        "DANGER_TINT": tk.DANGER_TINT,
        "OK": tk.OK,
        "PINK": tk.PINK,
        "CARD_PLATE": tk.CARD_PLATE,
        "INSET_PLATE": tk.INSET_PLATE,
        "ACC_TINT": tk.rgba(tk.ACC, 34),
        "AQUA_TINT": tk.rgba(tk.ACC_2, 30),
        "BLOOM_TINT": tk.rgba(tk.BLOOM, 130),
        # gradients
        "GRAD": grad,
        "GRAD_HOVER": grad_hover,
        "GRAD_PRESS": grad_press,
        "GRAD_H": grad_h,
        "TILE_GRAD": tile_grad,
        "TILE_GRAD_HOVER": tile_grad_hover,
        "HERO_BG": hero_bg,
        "BRAND_BG": brand_bg,
        # form
        "HUE": str(tk.HUE),
        "R_SM": str(tk.R_SM),
        "R": str(tk.R),
        "R_MD": str(tk.R_MD),
        "R_LG": str(tk.R_LG),
        "R_DOCK": str(tk.R_DOCK),
        "R_BTN": str(tk.R_BTN),
        "R_SEG": str(tk.R_SEG),
        "R_CHIP": str(tk.R_CHIP),
        "BW": str(tk.BW),
        # type
        "FONT_DISPLAY": tk.FONT_DISPLAY,
        "FONT_BODY": tk.FONT_BODY,
        "FONT_MONO": tk.FONT_MONO,
        "FS_MICRO": str(tk.FS_MICRO),
        "FS_SMALL": str(tk.FS_SMALL),
        "FS_BODY": str(tk.FS_BODY),
        "FS_LG": str(tk.FS_LG),
        "FS_H3": str(tk.FS_H3),
        "FS_H2": str(tk.FS_H2),
        "FS_H1": str(tk.FS_H1),
        "FS_HERO": str(tk.FS_HERO),
        # assets
        "ICON_CHECK": _asset("check-dark.svg"),
        "ICON_CHEVRON": _asset("chevron-down.svg"),
    }


_TEMPLATE = Template("""/* ════════════════════════════════════════════════════════════════════
   CYBER SAKURA — desktop stylesheet generated from theme/tokens.py
   Theme Pack 150 · design id: cyber-sakura · hue ${HUE}
   Values are never edited here; change tokens.py instead.
   ════════════════════════════════════════════════════════════════════ */

* {
    color: ${INK};
    font-family: "${FONT_BODY}";
    font-size: ${FS_BODY}px;
    outline: 0;
}
QWidget { background: transparent; }
QMainWindow { background: transparent; }
QDialog, QMessageBox { background-color: ${SURF_SOLID}; }
QMessageBox QLabel { color: ${INK}; font-size: ${FS_BODY}px; }
QMessageBox QPushButton { min-width: 96px; min-height: 48px; }
QToolTip {
    background-color: ${BG_DEEP};
    color: ${INK};
    border: ${BW}px solid ${LINE};
    border-radius: ${R_SM}px;
    padding: 6px 10px;
    font-family: "${FONT_MONO}";
    font-size: ${FS_MICRO}px;
}

/* ── title bar ─────────────────────────────────────────────────────── */
QWidget#TitleBar { background: transparent; }
QLabel#WindowTitle {
    color: ${MUTE};
    font-family: "${FONT_MONO}";
    font-size: ${FS_MICRO}px;
}
QPushButton#MinButton, QPushButton#MaxButton, QPushButton#CloseButton {
    background: transparent;
    border: ${BW}px solid transparent;
    border-radius: 14px;
    padding: 0;
    min-height: 0;
}
QPushButton#MinButton:hover, QPushButton#MaxButton:hover {
    background: ${SURF_2};
    border-color: ${LINE_SOFT};
}
QPushButton#CloseButton:hover {
    background: ${DANGER_TINT};
    border-color: ${DANGER};
}

/* ── navigation dock ───────────────────────────────────────────────── */
QFrame#NavDock {
    background-color: ${SURF_GLASS};
    border: ${BW}px solid ${LINE_SOFT};
    border-radius: ${R_DOCK}px;
}
QLabel#NavBrand {
    font-family: "${FONT_DISPLAY}";
    font-size: 23px;
    font-weight: 700;
    color: ${INK};
}
QLabel#NavKanji {
    font-family: "${FONT_DISPLAY}";
    font-size: ${FS_SMALL}px;
    color: ${ACC};
}
QLabel#NavTagline {
    font-family: "${FONT_MONO}";
    font-size: ${FS_MICRO}px;
    color: ${MUTE};
}
QPushButton#NavItem {
    background: transparent;
    border: ${BW}px solid transparent;
    border-radius: ${R_BTN}px;
    padding: 0 18px;
    text-align: left;
    color: ${MUTE};
    font-size: ${FS_BODY}px;
    font-weight: 500;
}
QPushButton#NavItem:hover { background: ${SURF}; color: ${INK}; }
QPushButton#NavItem:checked {
    background: ${ACC};
    border-color: ${ACC};
    color: ${ACC_INK};
    font-weight: 700;
}
QPushButton#NavItem:checked:hover { background: ${ACC_SOFT}; border-color: ${ACC_SOFT}; }
QFrame#NavFooter {
    background: ${SURF};
    border: 1px solid ${LINE_FAINT};
    border-radius: ${R_MD}px;
}
QLabel#NavVersion { color: ${ACC}; font-family: "${FONT_MONO}"; font-size: 10px; }
QLabel#NavAuthor { color: ${MUTE}; font-size: ${FS_SMALL}px; }

/* ── top bar ───────────────────────────────────────────────────────── */
QLabel#Crumb {
    color: ${ACC};
    font-family: "${FONT_MONO}";
    font-size: ${FS_MICRO}px;
}
QFrame#StatusPill {
    background: ${CARD_PLATE};
    border: 1px solid ${LINE_FAINT};
    border-radius: ${R_CHIP}px;
}
QLabel#ConnectionBar {
    color: ${INK};
    font-family: "${FONT_MONO}";
    font-size: ${FS_MICRO}px;
}
QLabel#StatusDot { background: ${OK}; border-radius: 4px; }

/* ── typography ────────────────────────────────────────────────────── */
QLabel#PageKicker, QLabel#SectionLabel {
    color: ${ACC};
    font-family: "${FONT_MONO}";
    font-size: ${FS_MICRO}px;
}
QLabel#SectionLabel { color: ${MUTE}; }
QLabel#PageHeading {
    font-family: "${FONT_DISPLAY}";
    font-size: ${FS_H1}px;
    font-weight: 700;
    color: ${INK};
}
QLabel#PageSubtitle { color: ${MUTE}; font-size: ${FS_BODY}px; }
QLabel#MutedText { color: ${MUTE}; font-size: ${FS_BODY}px; }
QLabel#HintText { color: ${MUTE}; font-size: ${FS_SMALL}px; }
QLabel#MetaText {
    color: ${MUTE};
    font-family: "${FONT_MONO}";
    font-size: ${FS_MICRO}px;
}
QLabel#CardHeading { font-size: 20px; font-weight: 700; color: ${INK}; }
QLabel#DetailTitle {
    font-family: "${FONT_DISPLAY}";
    font-size: 26px;
    font-weight: 700;
    color: ${INK};
}
QLabel#DetailDescription { color: ${MUTE}; font-size: ${FS_LG}px; }
QLabel#InfoLabel {
    color: ${MUTE};
    font-family: "${FONT_MONO}";
    font-size: ${FS_MICRO}px;
}
QLabel#InfoValue { color: ${INK}; font-size: ${FS_BODY}px; }
QLabel#InfoMono {
    color: ${INK};
    font-family: "${FONT_MONO}";
    font-size: ${FS_SMALL}px;
}
QLabel#HeroNumber {
    font-family: "${FONT_DISPLAY}";
    font-size: ${FS_HERO}px;
    font-weight: 700;
    color: ${INK};
}
QLabel#HeroPercent {
    font-family: "${FONT_MONO}";
    font-size: ${FS_H2}px;
    color: ${ACC};
}
QLabel#EmptyTitle { font-size: 18px; font-weight: 700; color: ${INK}; }
QLabel#EmptyText { font-size: 13px; color: ${MUTE}; }
QLabel#OrLabel {
    color: ${MUTE};
    font-family: "${FONT_MONO}";
    font-size: ${FS_MICRO}px;
}
QFrame#Rule { background: ${LINE_FAINT}; border: 0; }

/* ── cards ─────────────────────────────────────────────────────────── */
QFrame#PanelCard, QFrame#DetailPanel {
    background: ${CARD_PLATE};
    border: ${BW}px solid ${LINE_FAINT};
    border-radius: ${R_LG}px;
}
QFrame#InsetCard {
    background: ${INSET_PLATE};
    border: 1px solid ${LINE_FAINT};
    border-radius: ${R_MD}px;
}
QFrame#WelcomePill {
    background: ${CARD_PLATE};
    border: 1px solid ${LINE_FAINT};
    border-radius: ${R_BTN}px;
}
QLabel#WelcomeText {
    color: ${INK};
    font-family: "${FONT_MONO}";
    font-size: ${FS_SMALL}px;
}
QFrame#Chip {
    background: ${SURF};
    border: 1px solid ${LINE_FAINT};
    border-radius: ${R_CHIP}px;
}
QLabel#ChipText {
    color: ${INK};
    font-family: "${FONT_MONO}";
    font-size: ${FS_MICRO}px;
}
/* ── buttons ───────────────────────────────────────────────────────── */
QPushButton {
    background: ${SURF};
    border: ${BW}px solid ${LINE_SOFT};
    border-radius: ${R_BTN}px;
    padding: 0 24px;
    color: ${INK};
    font-size: ${FS_BODY}px;
    font-weight: 500;
}
QPushButton:hover { background: ${SURF_2}; border-color: ${ACC}; }
QPushButton:pressed { background: ${SURF_HOVER}; }
QPushButton:disabled { color: ${MUTE}; border-color: ${LINE_FAINT}; background: transparent; }

/* The transparent border reserves the focus-ring width. Without it the
   :focus border would shrink the content rect and clip the label. */
QPushButton#PrimaryButton {
    background: ${GRAD};
    border: ${BW}px solid transparent;
    color: ${ACC_INK};
    font-weight: 700;
    padding: 0 30px;
}
QPushButton#PrimaryButton:hover { background: ${GRAD_HOVER}; }
QPushButton#PrimaryButton:pressed { background: ${GRAD_PRESS}; }
QPushButton#PrimaryButton:disabled { background: ${SURF_2}; color: ${MUTE}; }

QPushButton#SecondaryButton {
    background: transparent;
    border: ${BW}px solid ${LINE};
    color: ${INK};
}
QPushButton#SecondaryButton:hover { background: ${SURF}; border-color: ${ACC}; }

QPushButton#DangerButton {
    background: ${DANGER_TINT};
    border: ${BW}px solid ${DANGER};
    color: ${DANGER_SOFT};
}
QPushButton#DangerButton:hover { background: ${rgba(DANGER, 62)}; color: ${INK}; }
QPushButton#DangerButton:disabled { background: transparent; color: ${MUTE}; border-color: ${LINE_FAINT}; }

QPushButton#TextButton {
    background: transparent;
    border: ${BW}px solid transparent;
    border-radius: ${R}px;
    color: ${ACC};
    padding: 0 12px;
    font-family: "${FONT_MONO}";
    font-size: ${FS_SMALL}px;
}
QPushButton#TextButton:hover { color: ${ACC_SOFT}; background: ${SURF}; }

QPushButton#IconButton {
    background: transparent;
    border: 0;
    border-radius: 16px;
    padding: 0;
}
QPushButton#IconButton:hover { background: ${SURF_2}; }
QPushButton#IconButton:pressed { background: ${SURF_HOVER}; }

QPushButton#ChipButton {
    background: ${SURF};
    border: 1px solid ${LINE_FAINT};
    border-radius: ${R_CHIP}px;
    padding: 0 14px;
    color: ${MUTE};
    font-family: "${FONT_MONO}";
    font-size: ${FS_MICRO}px;
}
QPushButton#ChipButton:hover { border-color: ${ACC}; color: ${ACC}; }
QPushButton#ChipButton:pressed { background: ${SURF_2}; }

/* keyboard focus — the global outline is disabled, so the existing border is
   recoloured. Focus never changes a border's width: every button that has no
   border at rest reserves a transparent one instead. */
QPushButton:focus { border-color: ${ACC_2}; }
QPushButton#PrimaryButton:focus { border-color: ${INK}; }
QPushButton#NavItem:focus { border-color: ${ACC_2}; }
QPushButton#Segment:focus { border-color: ${ACC_2}; }
QPushButton#TextButton:focus { border-color: ${ACC_2}; }
QCheckBox:focus { color: ${ACC_2}; }

/* ── bento tiles ───────────────────────────────────────────────────── */
QPushButton#ActionTile {
    background: ${SURF};
    border: ${BW}px solid ${LINE_FAINT};
    border-radius: ${R_LG}px;
    padding: 0;
}
QPushButton#ActionTile:hover { background: ${SURF_2}; border-color: ${ACC}; }
QPushButton#ActionTile:pressed { background: ${SURF_HOVER}; }
QPushButton#ActionTileHero {
    background: ${TILE_GRAD};
    border: ${BW}px solid ${LINE_SOFT};
    border-radius: ${R_LG}px;
    padding: 0;
}
QPushButton#ActionTileHero:hover { background: ${TILE_GRAD_HOVER}; border-color: ${ACC}; }
QPushButton#ActionTileHero:pressed { background: ${TILE_GRAD}; }
QLabel#TileTitle { font-size: ${FS_H3}px; font-weight: 700; color: ${INK}; }
QLabel#TileHeroTitle {
    font-family: "${FONT_DISPLAY}";
    font-size: 25px;
    font-weight: 700;
    color: ${INK};
}
QLabel#TileCaption { font-size: 13px; color: ${MUTE}; }
QLabel#TileIndex {
    color: ${ACC};
    font-family: "${FONT_MONO}";
    font-size: ${FS_MICRO}px;
}

/* ── segmented control ─────────────────────────────────────────────── */
QFrame#Segmented {
    background: ${SURF};
    border: 1px solid ${LINE_FAINT};
    border-radius: ${R_BTN}px;
}
/* No min-height here: a QSS min-height overrides the widget's own minimum
   height, and SegmentedControl sizes the pill at 44 px (= 2 x R_SEG). */
QPushButton#Segment {
    background: transparent;
    border: ${BW}px solid transparent;
    border-radius: ${R_SEG}px;
    padding: 0 22px;
    color: ${MUTE};
    font-family: "${FONT_MONO}";
    font-size: ${FS_SMALL}px;
}
QPushButton#Segment:hover { color: ${INK}; background: ${SURF}; }
QPushButton#Segment:checked {
    background: ${ACC};
    color: ${ACC_INK};
    font-weight: 700;
}

/* ── inputs ────────────────────────────────────────────────────────── */
QLineEdit {
    background: ${BG_DEEP};
    border: ${BW}px solid ${LINE_FAINT};
    border-radius: ${R_MD}px;
    padding: 8px 14px;
    min-height: 24px;
    color: ${INK};
    font-size: ${FS_BODY}px;
    selection-background-color: ${ACC};
    selection-color: ${ACC_INK};
}
QScrollArea#PageScroll { background: transparent; border: 0; }
QScrollArea#PageScroll > QWidget { background: transparent; }
QScrollArea#PageScroll > QWidget > QWidget { background: transparent; }
QLineEdit:hover { border-color: ${LINE_SOFT}; }
QLineEdit:focus { border-color: ${ACC}; }
QLineEdit:disabled { color: ${MUTE}; }

QFrame#SearchBar {
    background: ${BG_DEEP};
    border: ${BW}px solid ${LINE_SOFT};
    border-radius: 28px;
}
QFrame#SearchBar[focused="true"] { border-color: ${ACC}; }
QLineEdit#SearchInput {
    background: transparent;
    border: 0;
    border-radius: 0;
    padding: 0 6px;
    min-height: 46px;
    font-size: ${FS_LG}px;
}
QLineEdit#SearchInput:focus { border: 0; }

QComboBox {
    background: ${BG_DEEP};
    border: ${BW}px solid ${LINE_FAINT};
    border-radius: ${R_MD}px;
    padding: 10px 16px;
    min-height: 24px;
    color: ${INK};
    font-size: ${FS_BODY}px;
}
QComboBox:hover { border-color: ${LINE_SOFT}; }
QComboBox:focus, QComboBox:on { border-color: ${ACC}; }
QComboBox::drop-down {
    border: 0;
    width: 36px;
    subcontrol-origin: padding;
    subcontrol-position: center right;
}
QComboBox::down-arrow {
    image: url("${ICON_CHEVRON}");
    width: 14px;
    height: 14px;
}
QComboBox QAbstractItemView {
    background: ${SURF_SOLID};
    border: 1px solid ${LINE};
    border-radius: 10px;
    padding: 6px;
    color: ${INK};
    outline: 0;
    selection-background-color: ${ACC};
    selection-color: ${ACC_INK};
}

QCheckBox {
    color: ${INK};
    spacing: 10px;
    font-size: ${FS_BODY}px;
}
QCheckBox::indicator {
    width: 20px;
    height: 20px;
    border-radius: 6px;
    border: ${BW}px solid ${LINE_SOFT};
    background: ${BG_DEEP};
}
QCheckBox::indicator:hover { border-color: ${ACC}; }
QCheckBox::indicator:checked {
    background: ${ACC};
    border-color: ${ACC};
    image: url("${ICON_CHECK}");
}

/* ── lists ─────────────────────────────────────────────────────────── */
QListWidget#RepositoryList {
    background: transparent;
    border: 0;
    padding: 0;
}
QListWidget#RepositoryList::item {
    background: transparent;
    border: ${BW}px solid transparent;
    border-radius: ${R_MD}px;
}
QListWidget#RepositoryList::item:hover { background: ${SURF}; }
QListWidget#RepositoryList::item:selected {
    background: ${SURF_2};
    border-color: ${ACC};
}
QLabel#RepoName { font-size: 16px; font-weight: 700; color: ${INK}; }
QLabel#RepoOwner {
    color: ${MUTE};
    font-family: "${FONT_MONO}";
    font-size: ${FS_MICRO}px;
}
QLabel#RepoDesc { color: ${MUTE}; font-size: 13px; }
QLabel#RepoMonogram {
    background: ${SURF_2};
    border: ${BW}px solid ${LINE_SOFT};
    border-radius: ${R}px;
    color: ${ACC};
    font-family: "${FONT_DISPLAY}";
    font-size: ${FS_H3}px;
    font-weight: 700;
}

QListWidget#SettingsNavigation {
    background: transparent;
    border: 0;
    padding: 0;
}
QListWidget#SettingsNavigation::item {
    padding: 13px 14px;
    margin: 3px 0;
    border-radius: ${R_BTN}px;
    color: ${MUTE};
    font-size: ${FS_BODY}px;
}
QListWidget#SettingsNavigation::item:hover { background: ${SURF}; color: ${INK}; }
QListWidget#SettingsNavigation::item:selected {
    background: ${ACC};
    color: ${ACC_INK};
    font-weight: 700;
}

/* ── rows ──────────────────────────────────────────────────────────── */
QLabel#ActivityLine { color: ${INK}; font-size: ${FS_BODY}px; }
QLabel#ActivityTime {
    color: ${MUTE};
    font-family: "${FONT_MONO}";
    font-size: ${FS_MICRO}px;
}
QLabel#CheckTitle { color: ${INK}; font-size: ${FS_BODY}px; }
QLabel#CheckCaption { color: ${MUTE}; font-size: ${FS_SMALL}px; }
QLabel#StepDot {
    background: ${SURF_2};
    border: ${BW}px solid ${LINE_SOFT};
    border-radius: 10px;
}
/* ── text views, progress, scrollbars ──────────────────────────────── */
QTextBrowser#ReadmeView {
    background: ${BG_DEEP};
    border: 1px solid ${LINE_FAINT};
    border-radius: ${R_MD}px;
    padding: 18px 22px;
    color: ${INK};
    font-size: ${FS_BODY}px;
}
QTextEdit#LogConsole {
    background: ${BG_DEEP};
    border: 1px solid ${LINE_FAINT};
    border-radius: ${R_MD}px;
    padding: 14px 16px;
    color: ${ACC_2};
    font-family: "${FONT_MONO}";
    font-size: ${FS_SMALL}px;
    selection-background-color: ${ACC};
    selection-color: ${ACC_INK};
}
QProgressBar {
    background: ${BG_DEEP};
    border: 1px solid ${LINE_FAINT};
    border-radius: 6px;
    min-height: 10px;
    max-height: 10px;
    text-align: center;
    color: transparent;
}
QProgressBar::chunk { background: ${GRAD_H}; border-radius: 5px; }

QScrollBar:vertical {
    background: transparent;
    width: 10px;
    margin: 2px;
}
QScrollBar::handle:vertical {
    background: ${rgba(ACC, 90)};
    border-radius: 4px;
    min-height: 36px;
}
QScrollBar::handle:vertical:hover { background: ${ACC}; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }
QScrollBar:horizontal {
    background: transparent;
    height: 10px;
    margin: 2px;
}
QScrollBar::handle:horizontal {
    background: ${rgba(ACC, 90)};
    border-radius: 4px;
    min-width: 36px;
}
QScrollBar::handle:horizontal:hover { background: ${ACC}; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal { background: transparent; }

/* ── auth split ────────────────────────────────────────────────────── */
QFrame#LoginHero {
    border: ${BW}px solid ${LINE_SOFT};
    border-radius: ${R_LG}px;
    background: ${HERO_BG};
}
QLabel#HeroName {
    font-family: "${FONT_DISPLAY}";
    font-size: 56px;
    font-weight: 700;
    color: ${INK};
}
QLabel#HeroTagline {
    color: ${ACC};
    font-family: "${FONT_MONO}";
    font-size: ${FS_SMALL}px;
}
QLabel#HeroSub { color: ${MUTE}; font-size: ${FS_LG}px; }
QFrame#QuotePlate {
    background: ${SURF_2};
    border: 1px solid ${LINE_SOFT};
    border-radius: ${R_MD}px;
}
QLabel#QuoteText { color: ${INK}; font-size: ${FS_H3}px; font-weight: 500; }
QLabel#QuoteBy {
    color: ${MUTE};
    font-family: "${FONT_MONO}";
    font-size: ${FS_MICRO}px;
}
QFrame#LoginPanel {
    background: ${SURF_GLASS};
    border: ${BW}px solid ${LINE_SOFT};
    border-radius: ${R_LG}px;
}
QLabel#FormLabel {
    color: ${MUTE};
    font-family: "${FONT_MONO}";
    font-size: ${FS_MICRO}px;
}

/* ── settings ──────────────────────────────────────────────────────── */
QFrame#SettingsBrandPanel {
    background: ${BRAND_BG};
    border: ${BW}px solid ${LINE_SOFT};
    border-radius: ${R_LG}px;
}
QLabel#SettingsBrandName {
    font-family: "${FONT_DISPLAY}";
    font-size: 19px;
    font-weight: 700;
    color: ${INK};
}
QLabel#SettingsBrandVersion {
    color: ${ACC};
    font-family: "${FONT_MONO}";
    font-size: ${FS_MICRO}px;
}
QLabel#SettingsBrandQuote { color: ${MUTE}; font-size: ${FS_SMALL}px; }

/* ── modal dialog ──────────────────────────────────────────────────── */
QDialog#ThemeDialog { background: transparent; border: 0; }
QFrame#DialogPanel {
    background-color: ${SURF_SOLID};
    border: ${BW}px solid ${LINE_SOFT};
    border-radius: ${R_LG}px;
}
QLabel#DialogTitle {
    font-family: "${FONT_DISPLAY}";
    font-size: ${FS_H2}px;
    font-weight: 700;
    color: ${INK};
}
QLabel#DialogMessage { color: ${INK}; font-size: ${FS_LG}px; }
QLabel#DialogDetails { color: ${MUTE}; font-size: ${FS_BODY}px; }

QSplitter::handle { background: transparent; }
""".replace("${rgba(DANGER, 62)}", tk.rgba(tk.DANGER, 62))
    .replace("${rgba(ACC, 90)}", tk.rgba(tk.ACC, 90)))


def build_stylesheet() -> str:
    """Return the full QSS for the CYBER SAKURA theme."""
    return _TEMPLATE.substitute(_build_mapping())
