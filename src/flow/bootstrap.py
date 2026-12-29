"""Application composition root.

Wires infrastructure and presentation together. Domain and application
layers must remain free of Qt and SQLite imports.
"""

from __future__ import annotations

import sys
import traceback
from collections.abc import Sequence

from PySide6.QtWidgets import QApplication, QMessageBox

from flow import __version__
from flow.application.accounts.use_cases import AccountService
from flow.application.settings.use_cases import THEME_SYSTEM, SettingsService
from flow.application.transactions.use_cases import TransactionService
from flow.core.clock import SystemClock
from flow.core.errors import FlowError
from flow.infrastructure.database.factory import sqlite_uow_factory
from flow.infrastructure.database.initialize import initialize_storage
from flow.presentation.application.theme import (
    apply_dark_theme,
    apply_theme,
    current_theme_mode,
    current_tokens,
)
from flow.presentation.application.window import MainWindow
from flow.presentation.context import AppContext


def create_application(argv: Sequence[str] | None = None) -> QApplication:
    """Create or reuse the Qt application instance."""
    existing = QApplication.instance()
    if isinstance(existing, QApplication):
        application = existing
    else:
        arguments = list(argv) if argv is not None else sys.argv
        application = QApplication(arguments)

    application.setApplicationName("flow")
    application.setApplicationDisplayName("flow")
    application.setOrganizationName("flow")
    application.setApplicationVersion(__version__)
    application.setDesktopFileName("flow")
    apply_dark_theme(application)
    return application


def run(argv: Sequence[str] | None = None) -> int:
    """Create the main window and run the desktop application."""
    application = create_application(argv)
    try:
        storage = initialize_storage()
    except (FlowError, OSError) as exc:
        traceback.print_exc()
        reason = str(exc) if isinstance(exc, FlowError) else "The data folder is not accessible."
        QMessageBox.critical(None, "flow", f"flow could not start. {reason}")
        return 1
    try:
        factory = sqlite_uow_factory(storage.connection)
        clock = SystemClock()
        settings = SettingsService(factory)
        apply_theme(application, settings.theme(), settings.ui_scale())
        window_holder: list[MainWindow] = []

        def reapply_theme(mode: str) -> None:
            apply_theme(application, mode)
            if window_holder:
                window_holder[0].apply_scale()

        def reapply_scale(scale: int) -> None:
            apply_theme(application, settings.theme(), scale)
            if window_holder:
                window_holder[0].apply_scale()

        def follow_system_theme() -> None:
            if current_theme_mode() == THEME_SYSTEM and window_holder:
                apply_theme(application, THEME_SYSTEM)
                window_holder[0].refresh()

        application.styleHints().colorSchemeChanged.connect(follow_system_theme)

        window = MainWindow(
            AppContext(
                accounts=AccountService(factory, clock),
                transactions=TransactionService(factory, clock),
                settings=settings,
                apply_theme=reapply_theme,
                apply_scale=reapply_scale,
                theme_tokens=current_tokens,
            )
        )
        window_holder.append(window)
        window.apply_scale()
        window.show()
        return application.exec()
    finally:
        storage.close()
