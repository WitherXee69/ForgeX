"""Load the bundled CYBER SAKURA fonts (Zen Kaku Gothic New + JetBrains Mono)."""
from __future__ import annotations

from PySide6.QtGui import QFontDatabase

from . import tokens as tk

_LOADED: list[str] = []


def load_bundled_fonts() -> list[str]:
    """Register every TTF under ``assets/fonts`` with Qt; returns family names."""
    if _LOADED:
        return list(_LOADED)
    if not tk.FONT_DIR.exists():
        return []
    families: set[str] = set()
    for path in sorted(tk.FONT_DIR.glob("*.ttf")):
        font_id = QFontDatabase.addApplicationFont(str(path))
        if font_id != -1:
            families.update(QFontDatabase.applicationFontFamilies(font_id))
    _LOADED.extend(sorted(families))
    return list(_LOADED)
