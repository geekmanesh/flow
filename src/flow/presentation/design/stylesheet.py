"""Qt stylesheet generated from theme tokens."""

from __future__ import annotations

from flow.presentation.design.fonts import FONT_FAMILY
from flow.presentation.design.icons import icon_path
from flow.presentation.design.scale import DEFAULT_SCALE, scaled
from flow.presentation.design.tokens import ThemeTokens


def build_stylesheet(tokens: ThemeTokens, scale: int = DEFAULT_SCALE) -> str:
    """Return the application stylesheet for ``tokens`` at ``scale``."""

    def px(value: float) -> str:
        return f"{scaled(value, scale)}px"

    chevron = icon_path("chevron-down-muted").as_posix()
    check = icon_path("check-white").as_posix()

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
    border: none;
}}
QFrame#topbar {{
    background-color: {tokens.background};
    border: none;
}}
QFrame#card, QFrame#emptyState, QFrame#settingsCard {{
    background-color: {tokens.surface};
    border: {px(1)} solid {tokens.border};
    border-radius: {px(14)};
}}
QFrame#leadCard {{
    background-color: {tokens.accent};
    border: none;
    border-radius: {px(14)};
}}
QFrame#leadCard QLabel {{
    color: {tokens.accent_text};
    background: transparent;
}}
QLabel#sectionTitle {{
    font-size: {px(18)};
    font-weight: 700;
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
    font-size: {px(22)};
    font-weight: 700;
}}
QFrame#leadCard QLabel[role="metricValue"] {{
    font-size: {px(36)};
    font-weight: 800;
}}
QLabel#emptyTitle {{
    color: {tokens.text};
    font-size: {px(20)};
    font-weight: 700;
}}
QLabel#toast {{
    background-color: {tokens.overlay};
    color: {tokens.overlay_text};
    border: none;
    border-radius: {px(10)};
    padding: {px(10)} {px(18)};
    font-weight: 600;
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
    background-color: {tokens.surface};
    color: {tokens.text};
    border: {px(1)} solid {tokens.border};
    border-radius: {px(10)};
    padding: {px(8)} {px(16)};
    min-height: {px(22)};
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
    background-color: transparent;
    border: {px(1)} solid {tokens.border};
}}
QPushButton[kind="primary"] {{
    background-color: {tokens.accent};
    color: {tokens.accent_text};
    border: {px(1)} solid {tokens.accent};
    font-weight: 700;
}}
QPushButton[kind="primary"]:hover {{
    background-color: {tokens.accent_hover};
    border: {px(1)} solid {tokens.accent_hover};
}}
QPushButton[kind="primary"]:focus {{
    border: {px(1)} solid {tokens.text};
}}
QPushButton[kind="primary"]:disabled {{
    background-color: {tokens.surface_alt};
    color: {tokens.text_muted};
    border: {px(1)} solid {tokens.border};
}}
QPushButton[kind="danger"] {{
    background-color: transparent;
    color: {tokens.danger};
    border: {px(1)} solid {tokens.border};
}}
QPushButton[kind="danger"]:hover {{
    background-color: {tokens.hover};
    border: {px(1)} solid {tokens.danger};
}}
QPushButton[kind="danger"]:focus {{
    border: {px(1)} solid {tokens.focus};
}}
QPushButton[kind="danger"]:disabled {{
    color: {tokens.text_muted};
    border: {px(1)} solid {tokens.border};
    background-color: transparent;
}}
QPushButton[kind="nav"] {{
    background-color: transparent;
    border: {px(1)} solid transparent;
    border-radius: {px(10)};
    text-align: left;
    padding: {px(9)} {px(12)};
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
QPushButton[kind="nav"]:focus {{
    border: {px(1)} solid {tokens.focus};
}}
QPushButton[kind="nav"][collapsed="true"] {{
    text-align: center;
    padding: {px(9)} 0;
}}
QPushButton[kind="icon"] {{
    background-color: transparent;
    border: {px(1)} solid transparent;
    min-width: {px(22)};
    max-width: {px(22)};
    padding: {px(8)};
}}
QPushButton[kind="icon"]:hover {{
    background-color: {tokens.hover};
}}
QPushButton[kind="icon"]:focus {{
    border: {px(1)} solid {tokens.focus};
}}
QLineEdit, QComboBox, QDateEdit, QPlainTextEdit, QSpinBox {{
    background-color: {tokens.input};
    color: {tokens.text};
    border: {px(1)} solid {tokens.border};
    border-radius: {px(10)};
    padding: {px(8)} {px(12)};
    min-height: {px(22)};
    selection-background-color: {tokens.accent};
    selection-color: {tokens.accent_text};
}}
QLineEdit[role="search"] {{
    padding-left: {px(4)};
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
    width: {px(34)};
}}
QComboBox::down-arrow, QDateEdit::down-arrow {{
    image: url("{chevron}");
    width: {px(18)};
    height: {px(18)};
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
    color: {tokens.text};
    border: {px(1)} solid {tokens.border};
    border-radius: {px(14)};
    padding: {px(6)};
    outline: none;
    gridline-color: transparent;
    selection-background-color: {tokens.selection};
    selection-color: {tokens.text};
}}
QTableWidget:focus {{
    border: {px(1)} solid {tokens.focus};
}}
QHeaderView {{
    background-color: {tokens.surface};
    border: none;
}}
QHeaderView::section {{
    background-color: {tokens.surface};
    color: {tokens.text_muted};
    border: none;
    border-bottom: {px(1)} solid {tokens.border};
    padding: {px(8)} {px(12)};
    font-size: {px(14)};
    font-weight: 600;
}}
QTableWidget::item:selected {{
    background-color: {tokens.selection};
    color: {tokens.text};
}}
QTableWidget::item {{
    padding: 0 {px(9)};
    border: none;
    border-bottom: {px(1)} solid {tokens.surface_alt};
}}
QScrollBar::add-line, QScrollBar::sub-line {{
    width: 0;
    height: 0;
    border: none;
    background: none;
}}
QScrollBar::add-page, QScrollBar::sub-page {{
    background: none;
}}
QScrollBar:vertical {{
    background: transparent;
    width: {px(12)};
    margin: {px(2)};
}}
QScrollBar::handle:vertical {{
    background: {tokens.border};
    border-radius: {px(4)};
    min-height: {px(24)};
}}
QScrollBar:horizontal {{
    background: transparent;
    height: {px(12)};
    margin: {px(2)};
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
QCheckBox::indicator {{
    width: {px(18)};
    height: {px(18)};
    border: {px(1)} solid {tokens.text_muted};
    border-radius: {px(5)};
    background-color: {tokens.input};
}}
QCheckBox::indicator:focus {{
    border: {px(1)} solid {tokens.focus};
}}
QCheckBox::indicator:checked {{
    background-color: {tokens.accent};
    border: {px(1)} solid {tokens.accent};
    image: url("{check}");
}}
QCheckBox::indicator:checked:focus {{
    border: {px(1)} solid {tokens.text};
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
