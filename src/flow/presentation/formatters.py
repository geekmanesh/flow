"""Display labels for domain values."""

from __future__ import annotations

from flow.domain.accounts import AccountType
from flow.domain.money import Money
from flow.domain.transactions import TransactionStatus, TransactionType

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


def account_type_label(account_type: AccountType) -> str:
    return ACCOUNT_TYPE_LABELS[account_type]


def transaction_type_label(transaction_type: TransactionType) -> str:
    return TRANSACTION_TYPE_LABELS[transaction_type]


def status_label(status: TransactionStatus) -> str:
    if status is TransactionStatus.VOIDED:
        return "Voided"
    return "Posted"


def format_money(amount: Money) -> str:
    return amount.format()
