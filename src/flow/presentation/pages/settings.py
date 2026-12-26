"""Appearance and default currency settings."""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtWidgets import QComboBox, QFormLayout, QFrame, QLabel, QVBoxLayout, QWidget

from flow.application.settings.use_cases import THEME_DARK, THEME_LIGHT, THEME_SYSTEM
from flow.domain.currency import registered_currency_codes
from flow.presentation.components.feedback import show_error
from flow.presentation.components.widgets import page_header
from flow.presentation.context import AppContext


class SettingsPage(QWidget):
    """Persist theme and default currency."""

    def __init__(self, context: AppContext, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._context = context
        self.setObjectName("pageSettings")
        self._changed: Callable[[str], None] | None = None

        header = page_header("Settings", "Appearance and defaults stay on this device.")
        self._theme = QComboBox()
        self._theme.setObjectName("themeSelect")
        self._theme.setMaximumWidth(280)
        self._theme.addItem("Dark", THEME_DARK)
        self._theme.addItem("Light", THEME_LIGHT)
        self._theme.addItem("System", THEME_SYSTEM)
        self._currency = QComboBox()
        self._currency.setObjectName("defaultCurrencySelect")
        self._currency.setMaximumWidth(280)
        for code in registered_currency_codes():
            self._currency.addItem(code, code)

        appearance = QFrame()
        appearance.setObjectName("settingsCard")
        appearance_layout = QVBoxLayout(appearance)
        appearance_layout.setContentsMargins(20, 18, 20, 18)
        appearance_layout.setSpacing(12)
        appearance_title = QLabel("Appearance")
        appearance_title.setObjectName("pageSubtitle")
        form = QFormLayout()
        form.setSpacing(12)
        form.addRow("Theme", self._theme)
        form.addRow("Default currency", self._currency)
        appearance_layout.addWidget(appearance_title)
        appearance_layout.addLayout(form)

        storage = QFrame()
        storage.setObjectName("settingsCard")
        storage_layout = QVBoxLayout(storage)
        storage_layout.setContentsMargins(20, 18, 20, 18)
        storage_layout.setSpacing(8)
        storage_title = QLabel("Local storage")
        storage_title.setObjectName("pageSubtitle")
        storage_body = QLabel(
            "Financial data stays on this computer. The local database is not encrypted."
        )
        storage_body.setObjectName("muted")
        storage_body.setWordWrap(True)
        storage_layout.addWidget(storage_title)
        storage_layout.addWidget(storage_body)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)
        layout.addWidget(header)
        layout.addWidget(appearance)
        layout.addWidget(storage)
        layout.addStretch(1)

        self._theme.currentIndexChanged.connect(self._save_theme)
        self._currency.currentIndexChanged.connect(self._save_currency)

    def set_changed_handler(self, handler: Callable[[str], None]) -> None:
        self._changed = handler

    def refresh(self) -> None:
        self._theme.blockSignals(True)
        self._currency.blockSignals(True)
        theme_index = self._theme.findData(self._context.settings.theme())
        currency_index = self._currency.findData(self._context.settings.default_currency())
        if theme_index >= 0:
            self._theme.setCurrentIndex(theme_index)
        if currency_index >= 0:
            self._currency.setCurrentIndex(currency_index)
        self._theme.blockSignals(False)
        self._currency.blockSignals(False)

    def _save_theme(self) -> None:
        theme = self._theme.currentData()
        if not isinstance(theme, str):
            return
        try:
            saved = self._context.settings.set_theme(theme)
            self._context.apply_theme(saved)
        except Exception as exc:
            show_error(self, exc)
            return
        if self._changed is not None:
            self._changed("Theme saved")

    def _save_currency(self) -> None:
        currency = self._currency.currentData()
        if not isinstance(currency, str):
            return
        try:
            self._context.settings.set_default_currency(currency)
        except Exception as exc:
            show_error(self, exc)
            return
        if self._changed is not None:
            self._changed("Default currency saved")
