from datetime import UTC, date, datetime

import pytest

from flow.core.errors import InvariantViolation, ValidationError
from flow.core.identity import EntityId
from flow.domain.accounts import Account, AccountType
from flow.domain.currency import Currency
from flow.domain.money import Money
from flow.domain.transactions import (
    TransactionType,
    account_balance,
    balance_effect,
)
from flow.domain.transactions.ledger import LedgerTransaction

USD = Currency.from_code("USD")
CREATED = datetime(2026, 2, 1, 9, 0, tzinfo=UTC)
DAY = date(2026, 2, 1)


def _account(name: str, opening: str = "100.00") -> Account:
    return Account.open(
        name=name,
        account_type=AccountType.BANK,
        currency=USD,
        opening_balance=Money.from_major(opening, USD),
        created_at=CREATED,
    )


def test_income_increases_destination_balance() -> None:
    account = _account("Bank")
    income = LedgerTransaction.post(
        transaction_type=TransactionType.INCOME,
        amount=Money.from_major("25.00", USD),
        destination_account_id=account.id,
        occurred_on=DAY,
        created_at=CREATED,
    )
    assert account_balance(account, [income]).amount_minor == 12500
    assert income.counts_as_income is True
    assert income.counts_as_expense is False


def test_expense_decreases_source_balance() -> None:
    account = _account("Bank")
    expense = LedgerTransaction.post(
        transaction_type=TransactionType.EXPENSE,
        amount=Money.from_major("15.50", USD),
        source_account_id=account.id,
        occurred_on=DAY,
        created_at=CREATED,
    )
    assert account_balance(account, [expense]).amount_minor == 8450
    assert expense.counts_as_expense is True


def test_transfer_moves_value_without_changing_total_wealth() -> None:
    source = _account("Cash", "80.00")
    destination = _account("Bank", "20.00")
    transfer = LedgerTransaction.post(
        transaction_type=TransactionType.TRANSFER,
        amount=Money.from_major("30.00", USD),
        source_account_id=source.id,
        destination_account_id=destination.id,
        occurred_on=DAY,
        created_at=CREATED,
    )
    source_balance = account_balance(source, [transfer])
    destination_balance = account_balance(destination, [transfer])
    assert source_balance.amount_minor == 5000
    assert destination_balance.amount_minor == 5000
    assert (source_balance + destination_balance).amount_minor == 10000
    assert transfer.counts_as_income is False
    assert transfer.counts_as_expense is False


def test_voided_transaction_has_no_balance_effect() -> None:
    account = _account("Bank")
    expense = LedgerTransaction.post(
        transaction_type=TransactionType.EXPENSE,
        amount=Money.from_major("10.00", USD),
        source_account_id=account.id,
        occurred_on=DAY,
        created_at=CREATED,
    )
    expense.void()
    assert balance_effect(expense, account.id).is_zero
    assert account_balance(account, [expense]) == account.opening_balance
    with pytest.raises(InvariantViolation, match="already voided"):
        expense.void()


def test_transfer_requires_two_accounts() -> None:
    account_id = EntityId.new()
    with pytest.raises(ValidationError, match="two different"):
        LedgerTransaction.post(
            transaction_type=TransactionType.TRANSFER,
            amount=Money.from_major("5.00", USD),
            source_account_id=account_id,
            destination_account_id=account_id,
            occurred_on=DAY,
            created_at=CREATED,
        )


def test_edit_changes_balance_effect() -> None:
    account = _account("Bank")
    expense = LedgerTransaction.post(
        transaction_type=TransactionType.EXPENSE,
        amount=Money.from_major("10.00", USD),
        source_account_id=account.id,
        occurred_on=DAY,
        created_at=CREATED,
    )
    expense.replace_details(
        amount=Money.from_major("4.00", USD),
        occurred_on=DAY,
        description="Corrected",
        notes="",
        source_account_id=account.id,
        destination_account_id=None,
        category_id=None,
        contact_id=None,
        tags=(),
    )
    assert account_balance(account, [expense]).amount_minor == 9600
