"""User-facing error, confirmation, and toast helpers."""

from __future__ import annotations

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QLabel, QMessageBox, QWidget

from flow.core.errors import FlowError
from flow.presentation.design.scale import scaled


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


class Toast(QLabel):
    """Transient confirmation that does not interrupt the current page."""

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.setObjectName("toast")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.hide()
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.hide)

    def show_message(self, message: str) -> None:
        self.setText(message)
        self.adjustSize()
        self._place()
        self.show()
        self.raise_()
        self._timer.start(2400)

    def _place(self) -> None:
        parent = self.parentWidget()
        if parent is None:
            return
        margin = scaled(24)
        x = max(margin, (parent.width() - self.width()) // 2)
        y = max(margin, parent.height() - self.height() - scaled(48))
        self.move(x, y)
