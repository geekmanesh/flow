"""Appearance and default currency settings."""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtWidgets import QComboBox, QFormLayout, QFrame, QLabel, QVBoxLayout, QWidget

from flow.application.settings.use_cases import (
    THEME_DARK,
    THEME_LIGHT,
    THEME_SYSTEM,
    UI_SCALE_STEPS,
)
from flow.domain.currency import registered_currency_codes
from flow.presentation.components.feedback import show_error
from flow.presentation.components.widgets import apply_page_layout, page_header, section_title
from flow.presentation.context import AppContext
from flow.presentation.design.scale import scaled


class SettingsPage(QWidget):
    """Persist theme, interface scale, and default currency."""

    def __init__(self, context: AppContext, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._context = context
        self.setObjectName("pageSettings")
        self._changed: Callable[[str], None] | None = None

        header = page_header("Settings", "How flow looks and which currency comes first.")
        self._theme = QComboBox()
        self._theme.setObjectName("themeSelect")
        self._theme.setMaximumWidth(scaled(280))
        self._theme.addItem("Dark", THEME_DARK)
        self._theme.addItem("Light", THEME_LIGHT)
        self._theme.addItem("System", THEME_SYSTEM)
        self._scale = QComboBox()
        self._scale.setObjectName("scaleSelect")
        self._scale.setMaximumWidth(scaled(280))
        for step in UI_SCALE_STEPS:
            self._scale.addItem(f"{step}%", step)
        self._currency = QComboBox()
        self._currency.setObjectName("defaultCurrencySelect")
        self._currency.setMaximumWidth(scaled(280))
        for code in registered_currency_codes():
            self._currency.addItem(code, code)

        appearance = QFrame()
        appearance.setObjectName("settingsCard")
        appearance_layout = QVBoxLayout(appearance)
        appearance_layout.setContentsMargins(20, 18, 20, 18)
        appearance_layout.setSpacing(12)
        appearance_title = section_title("Preferences")
        form = QFormLayout()
        form.setSpacing(12)
        form.addRow("Theme", self._theme)
        form.addRow("Interface scale", self._scale)
        form.addRow("Default currency", self._currency)
        scale_hint = QLabel(
            "Press Ctrl++ or Ctrl+- to change the scale from any page, and Ctrl+0 to reset it."
        )
        scale_hint.setObjectName("muted")
        scale_hint.setWordWrap(True)
        appearance_layout.addWidget(appearance_title)
        appearance_layout.addLayout(form)
        appearance_layout.addWidget(scale_hint)
        self._appearance_layout = appearance_layout
        self._appearance_form = form

        storage = QFrame()
        storage.setObjectName("settingsCard")
        storage_layout = QVBoxLayout(storage)
        storage_layout.setContentsMargins(20, 18, 20, 18)
        storage_layout.setSpacing(8)
        storage_title = section_title("Your data")
        storage_body = QLabel(
            "Financial data stays on this computer. The local database is not encrypted."
        )
        storage_body.setObjectName("muted")
        storage_body.setWordWrap(True)
        storage_layout.addWidget(storage_title)
        storage_layout.addWidget(storage_body)
        self._storage_layout = storage_layout
        self._cards = (appearance, storage)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)
        layout.addWidget(header)
        layout.addWidget(appearance)
        layout.addWidget(storage)
        layout.addStretch(1)
        apply_page_layout(self)

        self._theme.currentIndexChanged.connect(self._save_theme)
        self._scale.currentIndexChanged.connect(self._save_scale)
        self._currency.currentIndexChanged.connect(self._save_currency)

    def apply_scale(self) -> None:
        apply_page_layout(self)
        width = scaled(280)
        self._theme.setMaximumWidth(width)
        self._scale.setMaximumWidth(width)
        self._currency.setMaximumWidth(width)
        self._appearance_layout.setContentsMargins(scaled(20), scaled(18), scaled(20), scaled(18))
        self._appearance_layout.setSpacing(scaled(12))
        self._appearance_form.setSpacing(scaled(12))
        self._storage_layout.setContentsMargins(scaled(20), scaled(18), scaled(20), scaled(18))
        self._storage_layout.setSpacing(scaled(8))
        for card in self._cards:
            card.setMaximumWidth(scaled(760))

    def set_changed_handler(self, handler: Callable[[str], None]) -> None:
        self._changed = handler

    def refresh(self) -> None:
        self._theme.blockSignals(True)
        self._scale.blockSignals(True)
        self._currency.blockSignals(True)
        theme_index = self._theme.findData(self._context.settings.theme())
        scale_index = self._scale.findData(self._context.settings.ui_scale())
        currency_index = self._currency.findData(self._context.settings.default_currency())
        if theme_index >= 0:
            self._theme.setCurrentIndex(theme_index)
        if scale_index >= 0:
            self._scale.setCurrentIndex(scale_index)
        if currency_index >= 0:
            self._currency.setCurrentIndex(currency_index)
        self._theme.blockSignals(False)
        self._scale.blockSignals(False)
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

    def _save_scale(self) -> None:
        scale = self._scale.currentData()
        if not isinstance(scale, int):
            return
        try:
            saved = self._context.settings.set_ui_scale(scale)
            self._context.apply_scale(saved)
        except Exception as exc:
            show_error(self, exc)
            return
        if self._changed is not None:
            self._changed(f"Scale {saved}%")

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
