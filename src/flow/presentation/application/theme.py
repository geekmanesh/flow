"""Apply light, dark, or system appearance."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QGuiApplication, QPalette
from PySide6.QtWidgets import QApplication

from flow.application.settings.use_cases import THEME_DARK, THEME_LIGHT, THEME_SYSTEM
from flow.presentation.design.fonts import application_font, load_application_fonts
from flow.presentation.design.scale import DEFAULT_SCALE, current_scale, set_current_scale
from flow.presentation.design.stylesheet import build_stylesheet
from flow.presentation.design.tokens import DARK, LIGHT, ThemeTokens

_CURRENT = DARK
_CURRENT_MODE = THEME_DARK


def resolve_theme(mode: str) -> ThemeTokens:
    """Return the concrete theme for a stored mode."""
    if mode == THEME_LIGHT:
        return LIGHT
    if mode == THEME_SYSTEM:
        scheme = QGuiApplication.styleHints().colorScheme()
        if scheme == Qt.ColorScheme.Light:
            return LIGHT
        return DARK
    return DARK


def current_tokens() -> ThemeTokens:
    """Return the tokens last applied to the application."""
    return _CURRENT


def current_theme_mode() -> str:
    """Return the theme mode last applied to the application."""
    return _CURRENT_MODE


def apply_theme(
    application: QApplication,
    mode: str = THEME_DARK,
    scale: int | None = None,
) -> ThemeTokens:
    """Apply palette, color scheme, font, and stylesheet for ``mode``."""
    global _CURRENT, _CURRENT_MODE
    if scale is not None:
        set_current_scale(scale)
    load_application_fonts()
    _CURRENT_MODE = mode
    if mode == THEME_SYSTEM:
        # Drop our own override first, otherwise Qt reports it as the system scheme.
        application.styleHints().unsetColorScheme()
    tokens = resolve_theme(mode)
    _CURRENT = tokens
    applied_scale = current_scale()
    application.setStyle("Fusion")
    if mode != THEME_SYSTEM:
        scheme = Qt.ColorScheme.Light if tokens.name == "light" else Qt.ColorScheme.Dark
        application.styleHints().setColorScheme(scheme)
    application.setPalette(_palette(tokens))
    application.setFont(application_font(applied_scale))
    application.setStyleSheet(build_stylesheet(tokens, applied_scale))
    return tokens


def apply_dark_theme(application: QApplication) -> None:
    """Apply the default dark theme."""
    apply_theme(application, THEME_DARK, DEFAULT_SCALE)


def _palette(tokens: ThemeTokens) -> QPalette:
    palette = QPalette()
    window = QColor(tokens.background)
    text = QColor(tokens.text)
    base = QColor(tokens.input)
    button = QColor(tokens.surface_alt)
    highlight = QColor(tokens.accent)
    muted = QColor(tokens.text_muted)
    palette.setColor(QPalette.ColorRole.Window, window)
    palette.setColor(QPalette.ColorRole.WindowText, text)
    palette.setColor(QPalette.ColorRole.Base, base)
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(tokens.surface_alt))
    palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(tokens.surface))
    palette.setColor(QPalette.ColorRole.ToolTipText, text)
    palette.setColor(QPalette.ColorRole.Text, text)
    palette.setColor(QPalette.ColorRole.Button, button)
    palette.setColor(QPalette.ColorRole.ButtonText, text)
    palette.setColor(QPalette.ColorRole.BrightText, QColor(tokens.danger))
    palette.setColor(QPalette.ColorRole.Link, highlight)
    palette.setColor(QPalette.ColorRole.Highlight, highlight)
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor(tokens.accent_text))
    palette.setColor(QPalette.ColorRole.PlaceholderText, muted)
    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.WindowText, muted)
    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Text, muted)
    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.ButtonText, muted)
    return palette
