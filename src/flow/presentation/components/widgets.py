"""Small reusable layout widgets."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


def styled_button(text: str, object_name: str, *, kind: str = "secondary") -> QPushButton:
    """Create a button. ``kind`` is primary, secondary, danger, or nav."""
    button = QPushButton(text)
    button.setObjectName(object_name)
    button.setProperty("kind", kind)
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    return button


def page_header(title: str, subtitle: str, action: QPushButton | None = None) -> QWidget:
    header = QWidget()
    layout = QHBoxLayout(header)
    layout.setContentsMargins(0, 0, 0, 0)
    text = QVBoxLayout()
    title_label = QLabel(title)
    title_label.setObjectName("pageTitle")
    subtitle_label = QLabel(subtitle)
    subtitle_label.setObjectName("pageSubtitle")
    text.addWidget(title_label)
    text.addWidget(subtitle_label)
    layout.addLayout(text, 1)
    if action is not None:
        layout.addWidget(action, 0, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
    return header


def metric_card(label: str, value: str, object_name: str) -> QFrame:
    card = QFrame()
    card.setObjectName("card")
    card.setMaximumHeight(110)
    layout = QVBoxLayout(card)
    layout.setContentsMargins(18, 16, 18, 16)
    layout.setSpacing(6)
    caption = QLabel(label)
    caption.setObjectName("metricLabel")
    amount = QLabel(value)
    amount.setObjectName(object_name)
    amount.setProperty("role", "metricValue")
    layout.addWidget(caption)
    layout.addWidget(amount)
    return card


def empty_state(title: str, body: str, action: QPushButton | None = None) -> QFrame:
    frame = QFrame()
    frame.setObjectName("emptyState")
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(28, 36, 28, 36)
    layout.setSpacing(10)
    heading = QLabel(title)
    heading.setObjectName("emptyTitle")
    heading.setAlignment(Qt.AlignmentFlag.AlignCenter)
    detail = QLabel(body)
    detail.setObjectName("muted")
    detail.setWordWrap(True)
    detail.setAlignment(Qt.AlignmentFlag.AlignCenter)
    layout.addWidget(heading)
    layout.addWidget(detail)
    if action is not None:
        layout.addWidget(action, 0, Qt.AlignmentFlag.AlignCenter)
    return frame
