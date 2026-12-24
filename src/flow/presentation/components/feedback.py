"""User-facing error and confirmation helpers."""

from __future__ import annotations

from PySide6.QtWidgets import QMessageBox, QWidget

from flow.core.errors import FlowError


def show_error(parent: QWidget, error: Exception) -> None:
    """Show a readable error without technical internals."""
    if isinstance(error, FlowError):
        QMessageBox.warning(parent, "flow", str(error))
        return
    QMessageBox.critical(parent, "flow", "Something went wrong. The change was not saved.")


def confirm(parent: QWidget, title: str, message: str) -> bool:
    """Ask the user to confirm a destructive or irreversible action."""
    result = QMessageBox.question(
        parent,
        title,
        message,
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        QMessageBox.StandardButton.No,
    )
    return result == QMessageBox.StandardButton.Yes
