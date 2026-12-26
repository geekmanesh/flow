"""Small reusable layout widgets."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)


def styled_button(text: str, object_name: str, *, kind: str = "secondary") -> QPushButton:
    """Create a button. ``kind`` is primary, secondary, danger, nav, or icon."""
    button = QPushButton(text)
    button.setObjectName(object_name)
    button.setProperty("kind", kind)
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
    return button


def search_field(object_name: str, placeholder: str) -> QLineEdit:
    field = QLineEdit()
    field.setObjectName(object_name)
    field.setPlaceholderText(placeholder)
    field.setClearButtonEnabled(True)
    field.setAccessibleName(placeholder)
    return field


def page_header(
    title: str,
    subtitle: str,
    *actions: QPushButton,
) -> QWidget:
    header = QWidget()
    layout = QHBoxLayout(header)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(10)
    text = QVBoxLayout()
    text.setSpacing(4)
    title_label = QLabel(title)
    title_label.setObjectName("pageTitle")
    subtitle_label = QLabel(subtitle)
    subtitle_label.setObjectName("pageSubtitle")
    text.addWidget(title_label)
    text.addWidget(subtitle_label)
    layout.addLayout(text, 1)
    for action in actions:
        layout.addWidget(action, 0, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
    return header


def metric_card(label: str, value: str, object_name: str) -> QFrame:
    card = QFrame()
    card.setObjectName("card")
    card.setMinimumHeight(96)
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
    layout.addStretch(1)
    return card


def empty_state(title: str, body: str, action: QPushButton | None = None) -> QFrame:
    frame = QFrame()
    frame.setObjectName("emptyState")
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(28, 28, 28, 28)
    layout.setSpacing(10)
    heading = QLabel(title)
    heading.setObjectName("emptyTitle")
    heading.setAlignment(Qt.AlignmentFlag.AlignCenter)
    detail = QLabel(body)
    detail.setObjectName("muted")
    detail.setWordWrap(True)
    detail.setAlignment(Qt.AlignmentFlag.AlignCenter)
    layout.addStretch(1)
    layout.addWidget(heading)
    layout.addWidget(detail)
    if action is not None:
        layout.addSpacing(8)
        layout.addWidget(action, 0, Qt.AlignmentFlag.AlignCenter)
    layout.addStretch(1)
    return frame


def data_table(object_name: str, headers: list[str]) -> QTableWidget:
    table = QTableWidget(0, len(headers))
    table.setObjectName(object_name)
    table.setHorizontalHeaderLabels(headers)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    table.horizontalHeader().setDefaultAlignment(
        Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
    )
    table.verticalHeader().setVisible(False)
    table.verticalHeader().setDefaultSectionSize(40)
    table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
    table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
    table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
    table.setAlternatingRowColors(True)
    table.setShowGrid(False)
    table.setWordWrap(False)
    table.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
    table.setMinimumHeight(180)
    return table


def scroll_page(content: QWidget) -> QScrollArea:
    area = QScrollArea()
    area.setWidgetResizable(True)
    area.setFrameShape(QFrame.Shape.NoFrame)
    area.setWidget(content)
    area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
    return area


def detail_row(label: str, value: str, object_name: str) -> QWidget:
    row = QWidget()
    layout = QVBoxLayout(row)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(2)
    caption = QLabel(label)
    caption.setObjectName("detailLabel")
    text = QLabel(value)
    text.setObjectName(object_name)
    text.setProperty("role", "detailValue")
    text.setWordWrap(True)
    text.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    layout.addWidget(caption)
    layout.addWidget(text)
    return row
