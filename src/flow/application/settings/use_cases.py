"""Application settings services."""

from __future__ import annotations

from flow.application.settings.ports import SettingsUnitOfWorkFactory
from flow.core.errors import ValidationError
from flow.domain.currency import Currency

THEME_KEY = "theme"
DEFAULT_CURRENCY_KEY = "default_currency"
UI_SCALE_KEY = "ui_scale"
THEME_DARK = "dark"
THEME_LIGHT = "light"
THEME_SYSTEM = "system"
ALLOWED_THEMES = frozenset({THEME_DARK, THEME_LIGHT, THEME_SYSTEM})
DEFAULT_THEME = THEME_DARK
DEFAULT_CURRENCY = "IRR"
DEFAULT_UI_SCALE = 100
MIN_UI_SCALE = 80
MAX_UI_SCALE = 200
UI_SCALE_STEPS = (80, 90, 100, 110, 125, 150, 175, 200)


class SettingsService:
    """Read and persist user-facing application settings."""

    def __init__(self, uow_factory: SettingsUnitOfWorkFactory) -> None:
        self._uow_factory = uow_factory

    def theme(self) -> str:
        with self._uow_factory() as uow:
            value = uow.settings.get(THEME_KEY)
        if value in ALLOWED_THEMES:
            return value
        return DEFAULT_THEME

    def set_theme(self, theme: str) -> str:
        normalized = theme.strip().lower()
        if normalized not in ALLOWED_THEMES:
            raise ValidationError("Theme must be dark, light, or system.")
        with self._uow_factory() as uow:
            uow.settings.set(THEME_KEY, normalized)
            uow.commit()
        return normalized

    def default_currency(self) -> str:
        with self._uow_factory() as uow:
            value = uow.settings.get(DEFAULT_CURRENCY_KEY)
        if value is None:
            return DEFAULT_CURRENCY
        try:
            return Currency.from_code(value).code
        except ValidationError:
            return DEFAULT_CURRENCY

    def set_default_currency(self, currency_code: str) -> str:
        currency = Currency.from_code(currency_code)
        with self._uow_factory() as uow:
            uow.settings.set(DEFAULT_CURRENCY_KEY, currency.code)
            uow.commit()
        return currency.code

    def ui_scale(self) -> int:
        with self._uow_factory() as uow:
            value = uow.settings.get(UI_SCALE_KEY)
        if value is None:
            return DEFAULT_UI_SCALE
        try:
            parsed = int(value)
        except ValueError:
            return DEFAULT_UI_SCALE
        return _normalize_ui_scale(parsed)

    def set_ui_scale(self, scale: int) -> int:
        if scale < MIN_UI_SCALE or scale > MAX_UI_SCALE:
            raise ValidationError("Interface scale must be between 80% and 200%.")
        normalized = _normalize_ui_scale(scale)
        with self._uow_factory() as uow:
            uow.settings.set(UI_SCALE_KEY, str(normalized))
            uow.commit()
        return normalized


def _normalize_ui_scale(value: int) -> int:
    clamped = min(MAX_UI_SCALE, max(MIN_UI_SCALE, value))
    return min(UI_SCALE_STEPS, key=lambda step: (abs(step - clamped), step))
