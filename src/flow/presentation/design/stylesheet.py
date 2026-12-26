"""Qt stylesheet generated from theme tokens."""

from __future__ import annotations

from flow.presentation.design.tokens import ThemeTokens


def build_stylesheet(tokens: ThemeTokens) -> str:
    """Return the application stylesheet for ``tokens``."""
    return f"""
QMainWindow, QDialog {{
    background-color: {tokens.background};
    color: {tokens.text};
}}
QWidget {{
    color: {tokens.text};
    font-size: 14px;
}}
QWidget#shellRoot, QWidget#pageRoot, QStackedWidget, QScrollArea, QScrollArea > QWidget > QWidget {{
    background-color: {tokens.background};
}}
QFrame#sidebar {{
    background-color: {tokens.sidebar};
    border-right: 1px solid {tokens.border};
}}
QFrame#topbar {{
    background-color: {tokens.background};
    border-bottom: 1px solid {tokens.border};
}}
QFrame#header, QFrame#card, QFrame#emptyState, QFrame#settingsCard, QFrame#detailsCard {{
    background-color: {tokens.surface};
    border: 1px solid {tokens.border};
    border-radius: 12px;
}}
QFrame#header {{
    border-radius: 0;
    border-left: none;
    border-right: none;
    border-top: none;
}}
QLabel#brand {{
    color: {tokens.text};
    font-size: 20px;
    font-weight: 700;
}}
QLabel#pageTitle {{
    color: {tokens.text};
    font-size: 24px;
    font-weight: 650;
}}
QLabel#pageSubtitle, QLabel#muted, QLabel#metricLabel, QLabel#detailLabel {{
    color: {tokens.text_muted};
    font-size: 13px;
}}
QLabel[role="metricValue"] {{
    color: {tokens.text};
    font-size: 22px;
    font-weight: 650;
}}
QLabel#emptyTitle {{
    color: {tokens.text};
    font-size: 18px;
    font-weight: 600;
}}
QLabel#toast {{
    background-color: {tokens.overlay};
    color: {tokens.text};
    border: 1px solid {tokens.border};
    border-radius: 10px;
    padding: 10px 16px;
}}
QLabel#formError {{
    color: {tokens.danger};
    font-size: 13px;
}}
QLabel[role="detailValue"] {{
    color: {tokens.text};
    font-size: 14px;
}}
QPushButton {{
    background-color: {tokens.surface_alt};
    color: {tokens.text};
    border: 1px solid {tokens.border};
    border-radius: 8px;
    padding: 8px 14px;
    min-height: 18px;
}}
QPushButton:hover {{
    background-color: {tokens.hover};
}}
QPushButton:focus {{
    border: 1px solid {tokens.focus};
}}
QPushButton:disabled {{
    color: {tokens.text_muted};
    background-color: {tokens.surface};
    border: 1px solid {tokens.border};
}}
QPushButton[kind="primary"] {{
    background-color: {tokens.accent};
    color: {tokens.accent_text};
    border: 1px solid {tokens.accent};
    font-weight: 600;
}}
QPushButton[kind="primary"]:hover {{
    background-color: {tokens.focus};
    border: 1px solid {tokens.focus};
}}
QPushButton[kind="primary"]:disabled {{
    background-color: {tokens.surface_alt};
    color: {tokens.text_muted};
    border: 1px solid {tokens.border};
}}
QPushButton[kind="danger"] {{
    background-color: transparent;
    color: {tokens.danger};
    border: 1px solid {tokens.danger};
}}
QPushButton[kind="danger"]:disabled {{
    color: {tokens.text_muted};
    border: 1px solid {tokens.border};
    background-color: transparent;
}}
QPushButton[kind="nav"] {{
    background-color: transparent;
    border: none;
    border-radius: 8px;
    text-align: left;
    padding: 10px 12px;
    color: {tokens.text_muted};
}}
QPushButton[kind="nav"]:hover {{
    background-color: {tokens.hover};
    color: {tokens.text};
}}
QPushButton[kind="nav"][active="true"] {{
    background-color: {tokens.selection};
    color: {tokens.text};
    font-weight: 600;
}}
QPushButton[kind="nav"][collapsed="true"] {{
    text-align: center;
    padding: 10px 0;
}}
QPushButton[kind="icon"] {{
    min-width: 36px;
    max-width: 36px;
    padding: 8px;
    font-weight: 700;
}}
QLineEdit, QComboBox, QDateEdit, QPlainTextEdit, QSpinBox {{
    background-color: {tokens.input};
    color: {tokens.text};
    border: 1px solid {tokens.border};
    border-radius: 8px;
    padding: 7px 10px;
    min-height: 20px;
    selection-background-color: {tokens.accent};
}}
QLineEdit:focus, QComboBox:focus, QDateEdit:focus, QPlainTextEdit:focus, QSpinBox:focus {{
    border: 1px solid {tokens.focus};
}}
QLineEdit:disabled, QComboBox:disabled, QDateEdit:disabled, QPlainTextEdit:disabled {{
    color: {tokens.text_muted};
}}
QComboBox::drop-down, QDateEdit::drop-down {{
    subcontrol-origin: padding;
    subcontrol-position: center right;
    border: none;
    width: 24px;
}}
QComboBox QAbstractItemView {{
    background-color: {tokens.surface};
    color: {tokens.text};
    border: 1px solid {tokens.border};
    selection-background-color: {tokens.selection};
    selection-color: {tokens.text};
    outline: none;
}}
QTableWidget {{
    background-color: {tokens.surface};
    alternate-background-color: {tokens.surface_alt};
    color: {tokens.text};
    border: 1px solid {tokens.border};
    border-radius: 12px;
    gridline-color: transparent;
    selection-background-color: {tokens.selection};
    selection-color: {tokens.text};
}}
QTableWidget:focus {{
    border: 1px solid {tokens.focus};
}}
QHeaderView::section {{
    background-color: {tokens.surface_alt};
    color: {tokens.text_muted};
    border: none;
    border-bottom: 1px solid {tokens.border};
    padding: 10px 12px;
    font-weight: 600;
}}
QTableWidget::item {{
    padding: 8px 12px;
}}
QStatusBar {{
    background-color: {tokens.sidebar};
    color: {tokens.text_muted};
    border-top: 1px solid {tokens.border};
}}
QScrollBar:vertical {{
    background: transparent;
    width: 10px;
    margin: 4px;
}}
QScrollBar::handle:vertical {{
    background: {tokens.border};
    border-radius: 4px;
    min-height: 24px;
}}
QScrollBar:horizontal {{
    background: transparent;
    height: 10px;
    margin: 4px;
}}
QScrollBar::handle:horizontal {{
    background: {tokens.border};
    border-radius: 4px;
    min-width: 24px;
}}
QCheckBox {{
    color: {tokens.text};
    spacing: 8px;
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
    border: 1px solid {tokens.border};
    padding: 6px 8px;
}}
"""
