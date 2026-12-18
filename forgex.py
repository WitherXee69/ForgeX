"""ForgeX entry point.

All core service instances are created here and injected into the UI.
"""
from __future__ import annotations

import sys

from PySide6.QtGui import QFont, QIcon
from PySide6.QtWidgets import QApplication

from core.context import Context
from core.engine import Engine
from core.handlers.exceptions.exceptions import FX_ExceptionHandler
from core.handlers.repo.fetcher import Fetcher
from core.handlers.repo.resolver import Resolver
from core.handlers.repo.validator import Validator

from utils.system import SystemUtils

from config.settings import Settings

from ui.desktop.controller.forgeController import ForgeXController

from ui.desktop.main_window import MainWindow
from ui.desktop.theme import tokens as tk
from ui.desktop.theme.fonts import load_bundled_fonts
from ui.desktop.theme.stylesheet import build_stylesheet


def main() -> int:
    settings = Settings()
    context = Context()
    exception_handler = FX_ExceptionHandler()
    system_utils = SystemUtils()

    fetcher = Fetcher(settings, exception_handler)
    validator = Validator(context, system_utils, exception_handler)
    resolver = Resolver(context, fetcher, validator)

    engine = Engine(context, fetcher, resolver)

    fxController = ForgeXController(engine=engine, context=context)

    # The UI never imports or constructs core classes itself; the controller
    # is the single seam between the engine and the desktop shell.
    app = QApplication(sys.argv)
    app.setApplicationName("ForgeX")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("Withering Studios")
    app.setStyle("Fusion")

    # CYBER SAKURA theme: bundled fonts first, then the generated stylesheet.
    load_bundled_fonts()
    app.setFont(QFont(tk.FONT_BODY, 10))
    app.setWindowIcon(QIcon(str(tk.APP_ICON)))
    app.setStyleSheet(build_stylesheet())

    window = MainWindow(fxController)
    window.show()
    return app.exec()


if __name__ == "__main__":
    main()
