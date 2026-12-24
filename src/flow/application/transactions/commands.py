"""Transaction commands."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True, slots=True)
class RecordIncomeCommand:
    account_id: str
    amount_major: str
    occurred_on: date
    description: str = ""
    notes: str = ""


@dataclass(frozen=True, slots=True)
class RecordExpenseCommand:
    account_id: str
    amount_major: str
    occurred_on: date
    description: str = ""
    notes: str = ""


@dataclass(frozen=True, slots=True)
class DepositCommand:
    account_id: str
    amount_major: str
    occurred_on: date
    description: str = ""
    notes: str = ""


@dataclass(frozen=True, slots=True)
class WithdrawCommand:
    account_id: str
    amount_major: str
    occurred_on: date
    description: str = ""
    notes: str = ""


@dataclass(frozen=True, slots=True)
class TransferCommand:
    source_account_id: str
    destination_account_id: str
    amount_major: str
    occurred_on: date
    description: str = ""
    notes: str = ""


@dataclass(frozen=True, slots=True)
class EditTransactionCommand:
    transaction_id: str
    amount_major: str
    occurred_on: date
    description: str
    notes: str = ""
    source_account_id: str | None = None
    destination_account_id: str | None = None
    tags: tuple[str, ...] | None = None
