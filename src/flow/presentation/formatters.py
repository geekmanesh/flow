"""Display labels for domain values."""

from __future__ import annotations

import re
from datetime import date, datetime

from PySide6.QtGui import QColor

from flow.domain.accounts import AccountType
from flow.domain.money import Money
from flow.domain.transactions import LedgerTransaction, TransactionStatus, TransactionType
from flow.presentation.design.tokens import ThemeTokens

ACCOUNT_TYPE_LABELS = {
    AccountType.CASH: "Cash",
    AccountType.BANK: "Bank",
    AccountType.SAVINGS: "Savings",
    AccountType.WALLET: "Wallet",
    AccountType.EMERGENCY_FUND: "Emergency fund",
    AccountType.OTHER: "Other",
}

TRANSACTION_TYPE_LABELS = {
    TransactionType.INCOME: "Income",
    TransactionType.EXPENSE: "Expense",
    TransactionType.DEPOSIT: "Deposit",
    TransactionType.WITHDRAWAL: "Withdrawal",
    TransactionType.TRANSFER: "Transfer",
    TransactionType.DEBT_REPAYMENT: "Debt repayment",
    TransactionType.DEBT_COLLECTION: "Debt collection",
    TransactionType.ADJUSTMENT: "Adjustment",
}

_INFLOW_TYPES = {
    TransactionType.INCOME,
    TransactionType.DEPOSIT,
    TransactionType.DEBT_COLLECTION,
}
_OUTFLOW_TYPES = {
    TransactionType.EXPENSE,
    TransactionType.WITHDRAWAL,
    TransactionType.DEBT_REPAYMENT,
}


def account_type_label(account_type: AccountType) -> str:
    return ACCOUNT_TYPE_LABELS[account_type]


def transaction_type_label(transaction_type: TransactionType) -> str:
    return TRANSACTION_TYPE_LABELS[transaction_type]


def status_label(status: TransactionStatus) -> str:
    if status is TransactionStatus.VOIDED:
        return "Voided"
    return "Posted"


def format_money(amount: Money) -> str:
    """Return a grouped display amount such as ``1,500.00 USD``."""
    major = amount.to_major()
    grouped = f"{major:,.{amount.currency.minor_units}f}"
    return f"{grouped} {amount.currency.code}"


_GROUPED_AMOUNT = re.compile(r"[+-]?[0-9]{1,3}(,[0-9]{3})+(\.[0-9]*)?")


def parse_amount_text(text: str) -> str:
    """Return typed amount text without the grouping used by ``format_money``.

    Misplaced commas are kept so validation rejects them instead of guessing.
    """
    cleaned = text.strip()
    if _GROUPED_AMOUNT.fullmatch(cleaned):
        return cleaned.replace(",", "")
    return cleaned


_MONTHS = (
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
)


def format_date(value: date) -> str:
    return f"{value.day:02d} {_MONTHS[value.month - 1]} {value.year}"


def format_datetime(value: datetime) -> str:
    """Return a timezone-aware instant in the computer's local time."""
    local = value.astimezone()
    return f"{format_date(local.date())}, {local.hour:02d}:{local.minute:02d}"


def amount_color(transaction: LedgerTransaction, tokens: ThemeTokens) -> QColor:
    if transaction.status is TransactionStatus.VOIDED:
        return QColor(tokens.text_muted)
    if transaction.transaction_type in _INFLOW_TYPES:
        return QColor(tokens.success)
    if transaction.transaction_type in _OUTFLOW_TYPES:
        return QColor(tokens.danger)
    return QColor(tokens.text)
