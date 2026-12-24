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
QWidget#shellRoot, QWidget#pageRoot, QStackedWidget {{
    background-color: {tokens.background};
}}
QFrame#sidebar {{
    background-color: {tokens.sidebar};
    border-right: 1px solid {tokens.border};
}}
QFrame#header, QFrame#card, QFrame#emptyState {{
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
QLabel#pageSubtitle, QLabel#muted, QLabel#metricLabel {{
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
QPushButton:disabled {{
    color: {tokens.text_muted};
}}
QPushButton[kind="primary"] {{
    background-color: {tokens.accent};
    color: {tokens.accent_text};
    border: 1px solid {tokens.accent};
    font-weight: 600;
}}
QPushButton[kind="danger"] {{
    background-color: transparent;
    color: {tokens.danger};
    border: 1px solid {tokens.danger};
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
QLineEdit, QComboBox, QDateEdit, QPlainTextEdit, QSpinBox {{
    background-color: {tokens.input};
    color: {tokens.text};
    border: 1px solid {tokens.border};
    border-radius: 8px;
    padding: 7px 10px;
    min-height: 20px;
    selection-background-color: {tokens.accent};
}}
QComboBox::drop-down, QDateEdit::drop-down {{
    border: none;
    width: 22px;
}}
QTableWidget {{
    background-color: {tokens.surface};
    alternate-background-color: {tokens.surface_alt};
    color: {tokens.text};
    border: 1px solid {tokens.border};
    border-radius: 12px;
    gridline-color: {tokens.border};
    selection-background-color: {tokens.selection};
    selection-color: {tokens.text};
}}
QHeaderView::section {{
    background-color: {tokens.surface_alt};
    color: {tokens.text_muted};
    border: none;
    border-bottom: 1px solid {tokens.border};
    padding: 8px 10px;
    font-weight: 600;
}}
QTableWidget::item {{
    padding: 8px;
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
QCheckBox {{
    color: {tokens.text};
    spacing: 8px;
}}
QMessageBox {{
    background-color: {tokens.surface};
}}
"""
