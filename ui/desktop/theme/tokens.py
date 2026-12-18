"""CYBER SAKURA design tokens — Theme Pack 150, design id ``cyber-sakura``.

Single source of truth for every colour, radius, font, size and timing value
used by the desktop UI. Components and the generated stylesheet reference
these names; raw values are never written inline (AGENT-DESIGN-RULES.md §1).

Re-branding follows the brief: change ``HUE`` only. Both accents, the line
colour and the canvas bloom are derived from that hue (|h| and |h - 150|).
"""
from __future__ import annotations

from pathlib import Path

from PySide6.QtGui import QColor

HUE = 340  # --tp-h for cyber-sakura

# ── brand-derived accents (oklch → sRGB, precomputed) ──────────────────────
ACC = "#ff92de"      # oklch(0.80 0.16 340)  --tp-acc
ACC_SOFT = "#ffb9ea"
ACC_PRESS = "#e07cc4"
ACC_2 = "#00e4db"    # oklch(0.82 0.16 190)  --tp-acc-2 (hue - 150)
ACC_2_SOFT = "#66f3ed"
ACC_2_PRESS = "#00c2ba"
ACC_INK = "#140812"  # --tp-acc-ink (text on accent)
LINE = "#9b357f"     # oklch(0.50 0.16 340)  --tp-line
BLOOM = "#7a1162"    # oklch(0.40 0.16 340)  canvas bloom
PINK = "#ffc8e6"     # rgba(255, 200, 230, ·) surface tint

# ── surfaces ────────────────────────────────────────────────────────────────
BG = "#140812"       # --tp-bg
BG_DEEP = "#0c050e"
SURF_SOLID = "#1a0b17"
SCRIM = "#0c050e"

# ── ink ─────────────────────────────────────────────────────────────────────
INK = "#ffeaf4"      # --tp-ink
MUTE = "#d6a3bc"     # --tp-mute

# ── semantic ────────────────────────────────────────────────────────────────
DANGER = "#ff5c7f"
DANGER_SOFT = "#ff9db2"
OK = ACC_2


def rgba(hex_color: str, alpha: int) -> str:
    """Qt stylesheet ``rgba(...)`` string for a token colour at alpha 0-255."""
    raw = hex_color.lstrip("#")
    red, green, blue = int(raw[0:2], 16), int(raw[2:4], 16), int(raw[4:6], 16)
    return f"rgba({red}, {green}, {blue}, {alpha})"


def color(hex_color: str, alpha: int = 255) -> QColor:
    """QColor from a token colour at alpha 0-255 (for painter code)."""
    raw = hex_color.lstrip("#")
    return QColor(int(raw[0:2], 16), int(raw[2:4], 16), int(raw[4:6], 16), alpha)


# ── translucent surface steps (7 % / 13 % tint, per --tp-surf / --tp-surf-2) ─
SURF = rgba(PINK, 18)
SURF_2 = rgba(PINK, 34)
SURF_HOVER = rgba(PINK, 26)
SURF_GLASS = rgba(BG, 216)
LINE_SOFT = rgba(LINE, 150)
LINE_FAINT = rgba(LINE, 74)
DANGER_TINT = rgba(DANGER, 38)
OK_TINT = rgba(OK, 34)

# Cards sit over the FX petals: a darker plate keeps body copy legible
# (AGENT-DESIGN-RULES §4: never put copy straight on the animated layer).
CARD_PLATE = rgba(BG, 150)
INSET_PLATE = rgba(BG, 115)

# ── form ────────────────────────────────────────────────────────────────────
R_SM = 8
R = 12
R_MD = 16
R_LG = 18
R_DOCK = 26
# Qt drops a border-radius that exceeds half the control's height, so every
# pill below is sized at least 2x its radius (see AGENT-DESIGN-RULES: pills).
R_BTN = 24   # pill for buttons >= 48 px tall
R_SEG = 22   # pill for the 44 px segmented tabs
R_CHIP = 14  # pill for >= 28 px chips
BW = 1.5

# ── type ────────────────────────────────────────────────────────────────────
FONT_DISPLAY = "Zen Kaku Gothic New"
FONT_BODY = "Zen Kaku Gothic New"
FONT_MONO = "JetBrains Mono"
FS_MICRO = 11
FS_SMALL = 12
FS_BODY = 14
FS_LG = 15
FS_H3 = 17
FS_H2 = 22
FS_H1 = 30
FS_DISPLAY = 42
FS_HERO = 64

# ── motion ──────────────────────────────────────────────────────────────────
DUR = 160
DUR_SLOW = 320
STAGGER = 40
PRESS = 0.98
FX_INTERVAL_MS = 33

# ── bundled assets ──────────────────────────────────────────────────────────
_DESKTOP_DIR = Path(__file__).resolve().parents[1]
FONT_DIR = _DESKTOP_DIR / "assets" / "fonts"
ICON_DIR = _DESKTOP_DIR / "assets" / "icons"
APP_ICON = ICON_DIR / "app-icon.svg"
