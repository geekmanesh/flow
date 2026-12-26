"""Qt stylesheet generated from theme tokens."""

from __future__ import annotations

from flow.presentation.design.fonts import FONT_FAMILY
from flow.presentation.design.scale import DEFAULT_SCALE, scaled
from flow.presentation.design.tokens import ThemeTokens


def build_stylesheet(tokens: ThemeTokens, scale: int = DEFAULT_SCALE) -> str:
    """Return the application stylesheet for ``tokens`` at ``scale``."""

    def px(value: float) -> str:
        return f"{scaled(value, scale)}px"

    return f"""
QMainWindow, QDialog {{
    background-color: {tokens.background};
    color: {tokens.text};
}}
QWidget {{
    color: {tokens.text};
    font-family: "{FONT_FAMILY}";
    font-size: {px(16)};
    font-weight: 500;
}}
QWidget#shellRoot, QWidget#pageRoot, QStackedWidget, QScrollArea, QScrollArea > QWidget > QWidget {{
    background-color: {tokens.background};
}}
QFrame#sidebar {{
    background-color: {tokens.sidebar};
    border-right: {px(1)} solid {tokens.border};
}}
QFrame#topbar {{
    background-color: {tokens.background};
    border-bottom: {px(1)} solid {tokens.border};
}}
QFrame#header, QFrame#card, QFrame#emptyState, QFrame#settingsCard, QFrame#detailsCard {{
    background-color: {tokens.surface};
    border: {px(1)} solid {tokens.border};
    border-radius: {px(12)};
}}
QFrame#header {{
    border-radius: 0;
    border-left: none;
    border-right: none;
    border-top: none;
}}
QLabel#brand {{
    color: {tokens.text};
    font-size: {px(22)};
    font-weight: 800;
}}
QLabel#pageTitle {{
    color: {tokens.text};
    font-size: {px(28)};
    font-weight: 700;
}}
QLabel#pageSubtitle, QLabel#muted, QLabel#metricLabel, QLabel#detailLabel {{
    color: {tokens.text_muted};
    font-size: {px(14)};
    font-weight: 500;
}}
QLabel[role="metricValue"] {{
    color: {tokens.text};
    font-size: {px(26)};
    font-weight: 700;
}}
QLabel#emptyTitle {{
    color: {tokens.text};
    font-size: {px(20)};
    font-weight: 700;
}}
QLabel#toast {{
    background-color: {tokens.overlay};
    color: {tokens.text};
    border: {px(1)} solid {tokens.border};
    border-radius: {px(10)};
    padding: {px(10)} {px(16)};
}}
QLabel#formError {{
    color: {tokens.danger};
    font-size: {px(14)};
}}
QLabel[role="detailValue"] {{
    color: {tokens.text};
    font-size: {px(16)};
}}
QPushButton {{
    background-color: {tokens.surface_alt};
    color: {tokens.text};
    border: {px(1)} solid {tokens.border};
    border-radius: {px(8)};
    padding: {px(8)} {px(14)};
    min-height: {px(20)};
    font-weight: 600;
}}
QPushButton:hover {{
    background-color: {tokens.hover};
}}
QPushButton:focus {{
    border: {px(1)} solid {tokens.focus};
}}
QPushButton:disabled {{
    color: {tokens.text_muted};
    background-color: {tokens.surface};
    border: {px(1)} solid {tokens.border};
}}
QPushButton[kind="primary"] {{
    background-color: {tokens.accent};
    color: {tokens.accent_text};
    border: {px(1)} solid {tokens.accent};
    font-weight: 700;
}}
QPushButton[kind="primary"]:hover {{
    background-color: {tokens.focus};
    border: {px(1)} solid {tokens.focus};
}}
QPushButton[kind="primary"]:disabled {{
    background-color: {tokens.surface_alt};
    color: {tokens.text_muted};
    border: {px(1)} solid {tokens.border};
}}
QPushButton[kind="danger"] {{
    background-color: transparent;
    color: {tokens.danger};
    border: {px(1)} solid {tokens.danger};
}}
QPushButton[kind="danger"]:disabled {{
    color: {tokens.text_muted};
    border: {px(1)} solid {tokens.border};
    background-color: transparent;
}}
QPushButton[kind="nav"] {{
    background-color: transparent;
    border: none;
    border-radius: {px(8)};
    text-align: left;
    padding: {px(10)} {px(12)};
    color: {tokens.text_muted};
    font-weight: 600;
}}
QPushButton[kind="nav"]:hover {{
    background-color: {tokens.hover};
    color: {tokens.text};
}}
QPushButton[kind="nav"][active="true"] {{
    background-color: {tokens.selection};
    color: {tokens.text};
    font-weight: 700;
}}
QPushButton[kind="nav"][collapsed="true"] {{
    text-align: center;
    padding: {px(10)} 0;
}}
QPushButton[kind="icon"] {{
    min-width: {px(40)};
    max-width: {px(40)};
    padding: {px(8)};
    font-weight: 700;
}}
QLineEdit, QComboBox, QDateEdit, QPlainTextEdit, QSpinBox {{
    background-color: {tokens.input};
    color: {tokens.text};
    border: {px(1)} solid {tokens.border};
    border-radius: {px(8)};
    padding: {px(8)} {px(12)};
    min-height: {px(22)};
    selection-background-color: {tokens.accent};
}}
QLineEdit:focus, QComboBox:focus, QDateEdit:focus, QPlainTextEdit:focus, QSpinBox:focus {{
    border: {px(1)} solid {tokens.focus};
}}
QLineEdit:disabled, QComboBox:disabled, QDateEdit:disabled, QPlainTextEdit:disabled {{
    color: {tokens.text_muted};
}}
QComboBox::drop-down, QDateEdit::drop-down {{
    subcontrol-origin: padding;
    subcontrol-position: center right;
    border: none;
    width: {px(24)};
}}
QComboBox QAbstractItemView {{
    background-color: {tokens.surface};
    color: {tokens.text};
    border: {px(1)} solid {tokens.border};
    selection-background-color: {tokens.selection};
    selection-color: {tokens.text};
    outline: none;
}}
QTableWidget {{
    background-color: {tokens.surface};
    alternate-background-color: {tokens.surface_alt};
    color: {tokens.text};
    border: {px(1)} solid {tokens.border};
    border-radius: {px(12)};
    gridline-color: transparent;
    selection-background-color: {tokens.selection};
    selection-color: {tokens.text};
}}
QTableWidget:focus {{
    border: {px(1)} solid {tokens.focus};
}}
QHeaderView::section {{
    background-color: {tokens.surface_alt};
    color: {tokens.text_muted};
    border: none;
    border-bottom: {px(1)} solid {tokens.border};
    padding: {px(10)} {px(12)};
    font-weight: 700;
}}
QTableWidget::item {{
    padding: {px(8)} {px(12)};
}}
QStatusBar {{
    background-color: {tokens.sidebar};
    color: {tokens.text_muted};
    border-top: {px(1)} solid {tokens.border};
}}
QScrollBar:vertical {{
    background: transparent;
    width: {px(10)};
    margin: {px(4)};
}}
QScrollBar::handle:vertical {{
    background: {tokens.border};
    border-radius: {px(4)};
    min-height: {px(24)};
}}
QScrollBar:horizontal {{
    background: transparent;
    height: {px(10)};
    margin: {px(4)};
}}
QScrollBar::handle:horizontal {{
    background: {tokens.border};
    border-radius: {px(4)};
    min-width: {px(24)};
}}
QCheckBox {{
    color: {tokens.text};
    spacing: {px(8)};
}}
QCheckBox:focus {{
    color: {tokens.text};
}}
QMessageBox {{
    background-color: {tokens.surface};
}}
QCalendarWidget QWidget {{
    background-color: {tokens.surface};
    color: {tokens.text};
}}
QToolTip {{
    background-color: {tokens.surface};
    color: {tokens.text};
    border: {px(1)} solid {tokens.border};
    padding: {px(6)} {px(8)};
}}
"""
