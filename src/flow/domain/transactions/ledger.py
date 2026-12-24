"""Posted ledger transactions and balance effects."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime
from enum import StrEnum

from flow.core.errors import InvariantViolation, ValidationError
from flow.core.identity import EntityId
from flow.domain.accounts import Account
from flow.domain.errors import CurrencyMismatchError
from flow.domain.money import Money


class TransactionType(StrEnum):
    """Kinds of posted financial activity."""

    INCOME = "income"
    EXPENSE = "expense"
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    TRANSFER = "transfer"
    DEBT_REPAYMENT = "debt_repayment"
    DEBT_COLLECTION = "debt_collection"
    ADJUSTMENT = "adjustment"


class TransactionStatus(StrEnum):
    """Lifecycle of a ledger transaction."""

    POSTED = "posted"
    VOIDED = "voided"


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


@dataclass(slots=True)
class LedgerTransaction:
    """A posted financial fact that can affect account balances."""

    id: EntityId
    transaction_type: TransactionType
    amount: Money
    source_account_id: EntityId | None
    destination_account_id: EntityId | None
    description: str
    occurred_on: date
    created_at: datetime
    category_id: EntityId | None = None
    contact_id: EntityId | None = None
    notes: str = ""
    tags: tuple[str, ...] = ()
    status: TransactionStatus = TransactionStatus.POSTED

    def __post_init__(self) -> None:
        self.description = self.description.strip()
        self.notes = self.notes.strip()
        self.tags = tuple(tag.strip() for tag in self.tags if tag.strip())
        if self.created_at.tzinfo is None:
            raise ValidationError("Transaction creation time must be timezone-aware.")
        if self.transaction_type is TransactionType.ADJUSTMENT:
            if self.amount.is_zero:
                raise ValidationError("Adjustment amount must not be zero.")
        elif not self.amount.is_positive:
            raise ValidationError("Transaction amount must be positive.")
        self._validate_accounts()

    @classmethod
    def post(
        cls,
        *,
        transaction_type: TransactionType,
        amount: Money,
        occurred_on: date,
        created_at: datetime,
        source_account_id: EntityId | None = None,
        destination_account_id: EntityId | None = None,
        description: str = "",
        category_id: EntityId | None = None,
        contact_id: EntityId | None = None,
        notes: str = "",
        tags: tuple[str, ...] = (),
        transaction_id: EntityId | None = None,
    ) -> LedgerTransaction:
        return cls(
            id=transaction_id if transaction_id is not None else EntityId.new(),
            transaction_type=transaction_type,
            amount=amount,
            source_account_id=source_account_id,
            destination_account_id=destination_account_id,
            description=description,
            occurred_on=occurred_on,
            created_at=created_at,
            category_id=category_id,
            contact_id=contact_id,
            notes=notes,
            tags=tags,
        )

    def void(self) -> None:
        if self.status is TransactionStatus.VOIDED:
            raise InvariantViolation("Transaction is already voided.")
        self.status = TransactionStatus.VOIDED

    def replace_details(
        self,
        *,
        amount: Money,
        occurred_on: date,
        description: str,
        notes: str,
        source_account_id: EntityId | None,
        destination_account_id: EntityId | None,
        category_id: EntityId | None,
        contact_id: EntityId | None,
        tags: tuple[str, ...],
    ) -> None:
        if self.status is TransactionStatus.VOIDED:
            raise InvariantViolation("Voided transactions cannot be edited.")
        if amount.currency != self.amount.currency:
            raise CurrencyMismatchError("Transaction currency cannot change.")
        self.amount = amount
        self.occurred_on = occurred_on
        self.description = description
        self.notes = notes
        self.source_account_id = source_account_id
        self.destination_account_id = destination_account_id
        self.category_id = category_id
        self.contact_id = contact_id
        self.tags = tags
        self.__post_init__()

    def _validate_accounts(self) -> None:
        if self.transaction_type in _INFLOW_TYPES:
            if self.destination_account_id is None or self.source_account_id is not None:
                raise ValidationError("Inflows require a destination account only.")
        elif self.transaction_type in _OUTFLOW_TYPES:
            if self.source_account_id is None or self.destination_account_id is not None:
                raise ValidationError("Outflows require a source account only.")
        elif self.transaction_type is TransactionType.TRANSFER:
            if self.source_account_id is None or self.destination_account_id is None:
                raise ValidationError("Transfers require source and destination accounts.")
            if self.source_account_id == self.destination_account_id:
                raise ValidationError("Transfers require two different accounts.")
        elif self.transaction_type is TransactionType.ADJUSTMENT and (
            (self.source_account_id is None) == (self.destination_account_id is None)
        ):
            raise ValidationError("Adjustments require exactly one account.")

    @property
    def counts_as_income(self) -> bool:
        return (
            self.status is TransactionStatus.POSTED
            and self.transaction_type is TransactionType.INCOME
        )

    @property
    def counts_as_expense(self) -> bool:
        return (
            self.status is TransactionStatus.POSTED
            and self.transaction_type is TransactionType.EXPENSE
        )


def balance_effect(transaction: LedgerTransaction, account_id: EntityId) -> Money:
    """Return the signed effect of a posted transaction on one account."""
    zero = Money.zero(transaction.amount.currency)
    if transaction.status is not TransactionStatus.POSTED:
        return zero

    amount = transaction.amount
    if transaction.transaction_type is TransactionType.ADJUSTMENT:
        if account_id in {transaction.source_account_id, transaction.destination_account_id}:
            return amount
        return zero
    if transaction.transaction_type is TransactionType.TRANSFER:
        if account_id == transaction.source_account_id:
            return -amount
        if account_id == transaction.destination_account_id:
            return amount
        return zero
    if transaction.transaction_type in _INFLOW_TYPES:
        return amount if account_id == transaction.destination_account_id else zero
    if transaction.transaction_type in _OUTFLOW_TYPES:
        return -amount if account_id == transaction.source_account_id else zero
    return zero


def account_balance(account: Account, transactions: Iterable[LedgerTransaction]) -> Money:
    """Derive an account balance from its opening balance and posted ledger."""
    balance = account.opening_balance
    for transaction in transactions:
        if transaction.amount.currency != account.currency:
            involved = {
                transaction.source_account_id,
                transaction.destination_account_id,
            }
            if account.id in involved:
                raise CurrencyMismatchError("Transaction currency must match the account currency.")
            continue
        balance = balance + balance_effect(transaction, account.id)
    return balance
