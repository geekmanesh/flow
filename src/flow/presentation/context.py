"""Services injected into the desktop shell."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from flow.application.accounts.use_cases import AccountService
from flow.application.settings.use_cases import SettingsService
from flow.application.transactions.use_cases import TransactionService
from flow.presentation.design.tokens import ThemeTokens


@dataclass(frozen=True, slots=True)
class AppContext:
    """Application services available to presentation pages."""

    accounts: AccountService
    transactions: TransactionService
    settings: SettingsService
    apply_theme: Callable[[str], None]
    apply_scale: Callable[[int], None]
    theme_tokens: Callable[[], ThemeTokens]
