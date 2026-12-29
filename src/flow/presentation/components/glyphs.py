"""Icons that stand for domain values."""

from __future__ import annotations

from PySide6.QtGui import QIcon

from flow.domain.accounts import AccountType
from flow.domain.transactions import LedgerTransaction, TransactionType
from flow.presentation.design.icons import icon
from flow.presentation.design.scale import scaled
from flow.presentation.design.tokens import ThemeTokens
from flow.presentation.formatters import amount_color

_ACCOUNT_ICONS = {
    AccountType.CASH: "banknote",
    AccountType.BANK: "landmark",
    AccountType.SAVINGS: "piggy-bank",
    AccountType.WALLET: "wallet",
    AccountType.EMERGENCY_FUND: "shield-check",
    AccountType.OTHER: "coins",
}

_TRANSACTION_ICONS = {
    TransactionType.INCOME: "arrow-down-left",
    TransactionType.DEPOSIT: "arrow-down-left",
    TransactionType.DEBT_COLLECTION: "arrow-down-left",
    TransactionType.EXPENSE: "arrow-up-right",
    TransactionType.WITHDRAWAL: "arrow-up-right",
    TransactionType.DEBT_REPAYMENT: "arrow-up-right",
    TransactionType.TRANSFER: "arrow-left-right",
    TransactionType.ADJUSTMENT: "scale",
}


def account_icon(account_type: AccountType, tokens: ThemeTokens) -> QIcon:
    return icon(_ACCOUNT_ICONS[account_type], tokens.text_muted, scaled(18))


def transaction_icon(transaction: LedgerTransaction, tokens: ThemeTokens) -> QIcon:
    """Arrow in for money received, arrow out for money spent."""
    color = amount_color(transaction, tokens).name()
    return icon(_TRANSACTION_ICONS[transaction.transaction_type], color, scaled(18))
