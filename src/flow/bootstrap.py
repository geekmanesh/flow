"""Application composition root.

Wires infrastructure and presentation together. Domain and application
layers must remain free of Qt and SQLite imports.
"""

from __future__ import annotations

import sys
from collections.abc import Sequence

from PySide6.QtWidgets import QApplication

from flow import __version__
from flow.infrastructure.database.initialize import initialize_storage
from flow.presentation.application.window import MainWindow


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
    return application


def run(argv: Sequence[str] | None = None) -> int:
    """Create the main window and run the desktop application."""
    application = create_application(argv)
    storage = initialize_storage()
    try:
        window = MainWindow()
        window.show()
        return application.exec()
    finally:
        storage.close()
