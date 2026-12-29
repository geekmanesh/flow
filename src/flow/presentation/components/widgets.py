"""Small reusable layout widgets."""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, QSize, Qt
from PySide6.QtGui import (
    QBrush,
    QColor,
    QIcon,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPaintEvent,
    QPen,
)
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from flow.presentation.design.icons import NEUTRAL_GLYPH, icon
from flow.presentation.design.scale import scaled

ROW_HEIGHT = 46
_LEAD_WAVE_COLORS = ("#ffffff", "#3dd68c")


def styled_button(text: str, object_name: str, *, kind: str = "secondary") -> QPushButton:
    """Create a button. ``kind`` is primary, secondary, danger, nav, or icon."""
    button = QPushButton(text)
    button.setObjectName(object_name)
    button.setProperty("kind", kind)
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    button.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
    return button


def set_button_icon(
    button: QPushButton,
    name: str,
    color: str,
    size: int,
    *,
    gap: int = 0,
) -> None:
    """Show a bundled icon on ``button``; ``gap`` widens the space before its label."""
    button.setIcon(icon(name, color, size, gap))
    button.setIconSize(QSize(size + gap, size))


def create_button(text: str, object_name: str, *, kind: str = "primary") -> QPushButton:
    """Create a button that starts a new record, marked with a plus."""
    button = styled_button(text, object_name, kind=kind)
    color = "#ffffff" if kind == "primary" else NEUTRAL_GLYPH
    button.setProperty("role", "create")
    set_button_icon(button, "plus", color, scaled(18), gap=scaled(4))
    return button


def search_field(object_name: str, placeholder: str) -> QLineEdit:
    field = QLineEdit()
    field.setObjectName(object_name)
    field.setPlaceholderText(placeholder)
    field.setClearButtonEnabled(True)
    field.setAccessibleName(placeholder)
    field.setProperty("role", "search")
    field.addAction(icon("search", NEUTRAL_GLYPH, 18), QLineEdit.ActionPosition.LeadingPosition)
    return field


def page_header(
    title: str,
    subtitle: str,
    *actions: QPushButton,
) -> QWidget:
    header = QWidget()
    layout = QHBoxLayout(header)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(scaled(10))
    text = QVBoxLayout()
    text.setSpacing(scaled(2))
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


def section_title(text: str) -> QLabel:
    label = QLabel(text)
    label.setObjectName("sectionTitle")
    return label


class LeadCard(QFrame):
    """Accent panel that carries the two currents of the flow logo."""

    value: QLabel | None = None

    def paintEvent(self, event: QPaintEvent) -> None:
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        area = QRectF(self.rect())
        clip = QPainterPath()
        clip.addRoundedRect(area, scaled(14), scaled(14))
        painter.setClipPath(clip)
        # Keep the amount on a plain background however long it gets.
        clear = area.width() * 0.4
        if self.value is not None:
            text_width = self.value.fontMetrics().horizontalAdvance(self.value.text())
            clear = max(clear, self.value.x() + text_width + scaled(16))
        if clear >= area.width():
            painter.end()
            return
        for index, color in enumerate(_LEAD_WAVE_COLORS):
            fade = QLinearGradient(QPointF(clear, 0), QPointF(area.width(), 0))
            start, end = QColor(color), QColor(color)
            start.setAlphaF(0.0)
            end.setAlphaF(0.34 if index == 0 else 0.62)
            fade.setColorAt(0, start)
            fade.setColorAt(1, end)
            pen = QPen(QBrush(fade), scaled(12 - index * 3))
            painter.setPen(pen)
            painter.drawPath(_current(area, area.height() * (0.62 + index * 0.24)))
        painter.end()


def _current(area: QRectF, baseline: float) -> QPainterPath:
    """Repeat the logo's rise and fall across the right side of ``area``."""
    period = float(scaled(190))
    rise = area.height() * 0.3
    x = area.width() + period * 0.3
    path = QPainterPath(QPointF(x, baseline))
    while x > area.width() * 0.3:
        middle, left = x - period / 2, x - period
        path.cubicTo(
            QPointF(x - period * 0.22, baseline),
            QPointF(middle + period * 0.19, baseline - rise),
            QPointF(middle, baseline - rise),
        )
        path.cubicTo(
            QPointF(middle - period * 0.19, baseline - rise),
            QPointF(left + period * 0.22, baseline),
            QPointF(left, baseline),
        )
        x = left
    return path


def metric_card(
    label: str,
    value: str,
    object_name: str,
    *,
    detail: str = "",
    lead: bool = False,
) -> QFrame:
    card = LeadCard() if lead else QFrame()
    card.setObjectName("leadCard" if lead else "card")
    card.setMinimumHeight(scaled(132))
    layout = QVBoxLayout(card)
    layout.setContentsMargins(scaled(18), scaled(16), scaled(18), scaled(16))
    layout.setSpacing(scaled(6))
    caption = QLabel(label)
    caption.setObjectName("metricLabel")
    amount = QLabel(value)
    amount.setObjectName(object_name)
    amount.setProperty("role", "metricValue")
    layout.addWidget(caption)
    layout.addWidget(amount)
    if isinstance(card, LeadCard):
        card.value = amount
    layout.addStretch(1)
    if detail:
        note = QLabel(detail)
        note.setObjectName("metricLabel")
        layout.addWidget(note)
    return card


def empty_state(title: str, body: str, action: QPushButton | None = None) -> QFrame:
    frame = QFrame()
    frame.setObjectName("emptyState")
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(scaled(28), scaled(28), scaled(28), scaled(28))
    layout.setSpacing(scaled(10))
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


def data_table(
    object_name: str,
    headers: list[str],
    *,
    stretch: tuple[int, ...] = (0,),
) -> QTableWidget:
    """Create a read-only table. ``stretch`` columns share the width others leave."""
    table = QTableWidget(0, len(headers))
    table.setObjectName(object_name)
    table.setHorizontalHeaderLabels(headers)
    header = table.horizontalHeader()
    header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
    # Measure only visible rows so long ledgers stay fast.
    header.setResizeContentsPrecision(0)
    header.setMinimumSectionSize(scaled(72))
    header.setHighlightSections(False)
    for column in stretch:
        header.setSectionResizeMode(column, QHeaderView.ResizeMode.Stretch)
    table.horizontalHeader().setDefaultAlignment(
        Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
    )
    table.verticalHeader().setVisible(False)
    table.verticalHeader().setDefaultSectionSize(scaled(ROW_HEIGHT))
    table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
    table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
    table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
    table.setIconSize(QSize(scaled(18), scaled(18)))
    table.setShowGrid(False)
    table.setWordWrap(False)
    table.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
    table.setMinimumHeight(scaled(180))
    return table


def table_cell(
    text: str,
    *,
    glyph: QIcon | None = None,
    color: str | None = None,
    numeric: bool = False,
    struck: bool = False,
) -> QTableWidgetItem:
    """Create one table cell; numeric cells align to the end."""
    item = QTableWidgetItem(text)
    item.setToolTip(text)
    if glyph is not None:
        item.setIcon(glyph)
    if color is not None:
        item.setForeground(QColor(color))
    if numeric:
        item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
    if struck:
        font = item.font()
        font.setStrikeOut(True)
        item.setFont(font)
    return item


def selected_row(table: QTableWidget) -> int | None:
    """Return the highlighted row, or None when nothing is highlighted."""
    rows = table.selectionModel().selectedRows()
    return rows[0].row() if rows else None


def restore_selection(table: QTableWidget, row: int | None) -> None:
    """Highlight ``row`` after a reload, or clear the highlight when it is None."""
    if row is None:
        table.setCurrentCell(-1, -1)
        table.clearSelection()
    elif row != selected_row(table):
        table.selectRow(row)


def scroll_page(content: QWidget) -> QScrollArea:
    area = QScrollArea()
    area.setWidgetResizable(True)
    area.setFrameShape(QFrame.Shape.NoFrame)
    area.setWidget(content)
    area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
    return area


def detail_row(label: str, value: str, object_name: str) -> QWidget:
    row = QWidget()
    layout = QHBoxLayout(row)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(scaled(12))
    caption = QLabel(label)
    caption.setObjectName("detailLabel")
    caption.setFixedWidth(scaled(130))
    caption.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    text = QLabel(value)
    text.setObjectName(object_name)
    text.setProperty("role", "detailValue")
    text.setWordWrap(True)
    text.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    layout.addWidget(caption)
    layout.addWidget(text, 1)
    return row


def apply_page_layout(widget: QWidget) -> None:
    """Scale the standard page margins and spacing."""
    layout = widget.layout()
    if isinstance(layout, QVBoxLayout):
        layout.setContentsMargins(scaled(28), scaled(24), scaled(28), scaled(24))
        layout.setSpacing(scaled(16))
