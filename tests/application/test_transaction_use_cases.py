import sqlite3
from datetime import date
from pathlib import Path

import pytest

from flow.application.accounts.commands import CreateAccountCommand
from flow.application.accounts.use_cases import AccountService
from flow.application.transactions.commands import (
    DepositCommand,
    RecordExpenseCommand,
    RecordIncomeCommand,
    WithdrawCommand,
)
from flow.application.transactions.use_cases import TransactionService
from flow.core.clock import SystemClock
from flow.core.errors import InvariantViolation, NotFoundError
from flow.domain.accounts import AccountType
from flow.domain.errors import InvalidMoneyError
from flow.domain.transactions import TransactionType
from flow.infrastructure.database.connection import close, connect
from flow.infrastructure.database.factory import sqlite_uow_factory
from flow.infrastructure.database.migrations.runner import apply_migrations


def _services(tmp_path: Path) -> tuple[sqlite3.Connection, AccountService, TransactionService]:
    connection = connect(tmp_path / "flow.db")
    apply_migrations(connection)
    factory = sqlite_uow_factory(connection)
    clock = SystemClock()
    return connection, AccountService(factory, clock), TransactionService(factory, clock)


def _open_account(accounts: AccountService, name: str = "Cash") -> str:
    created = accounts.create(
        CreateAccountCommand(
            name=name,
            account_type=AccountType.CASH,
            currency_code="USD",
            opening_balance_major="100.00",
        )
    )
    return str(created.id)


def test_income_and_deposit_increase_balance(tmp_path: Path) -> None:
    connection, accounts, transactions = _services(tmp_path)
    try:
        account_id = _open_account(accounts)
        income = transactions.record_income(
            RecordIncomeCommand(
                account_id=account_id,
                amount_major="25.00",
                occurred_on=date(2026, 3, 1),
                description="Salary",
            )
        )
        deposit = transactions.deposit(
            DepositCommand(
                account_id=account_id,
                amount_major="10.00",
                occurred_on=date(2026, 3, 2),
            )
        )
        assert income.transaction_type is TransactionType.INCOME
        assert deposit.transaction_type is TransactionType.DEPOSIT
        assert transactions.balance(account_id).amount_minor == 13500
        assert income.counts_as_income is True
        assert deposit.counts_as_income is False
    finally:
        close(connection)


def test_expense_and_withdrawal_decrease_balance(tmp_path: Path) -> None:
    connection, accounts, transactions = _services(tmp_path)
    try:
        account_id = _open_account(accounts)
        expense = transactions.record_expense(
            RecordExpenseCommand(
                account_id=account_id,
                amount_major="15.50",
                occurred_on=date(2026, 3, 3),
                description="Groceries",
            )
        )
        withdrawal = transactions.withdraw(
            WithdrawCommand(
                account_id=account_id,
                amount_major="20.00",
                occurred_on=date(2026, 3, 4),
            )
        )
        assert expense.transaction_type is TransactionType.EXPENSE
        assert withdrawal.transaction_type is TransactionType.WITHDRAWAL
        assert transactions.balance(account_id).amount_minor == 6450
        assert expense.counts_as_expense is True
        assert withdrawal.counts_as_expense is False
    finally:
        close(connection)


def test_history_filters_by_account_and_date(tmp_path: Path) -> None:
    connection, accounts, transactions = _services(tmp_path)
    try:
        cash_id = _open_account(accounts, "Cash")
        bank_id = _open_account(accounts, "Bank")
        transactions.record_income(
            RecordIncomeCommand(
                account_id=cash_id,
                amount_major="5.00",
                occurred_on=date(2026, 3, 1),
            )
        )
        transactions.record_expense(
            RecordExpenseCommand(
                account_id=bank_id,
                amount_major="2.00",
                occurred_on=date(2026, 3, 10),
            )
        )
        cash_history = transactions.history(account_id=cash_id)
        march = transactions.history(start=date(2026, 3, 1), end=date(2026, 3, 5))
        assert len(cash_history) == 1
        assert cash_history[0].transaction_type is TransactionType.INCOME
        assert len(march) == 1
        assert march[0].transaction_type is TransactionType.INCOME
    finally:
        close(connection)


def test_archived_account_rejects_new_transactions(tmp_path: Path) -> None:
    connection, accounts, transactions = _services(tmp_path)
    try:
        account_id = _open_account(accounts)
        accounts.archive(account_id)
        with pytest.raises(InvariantViolation, match="Archived"):
            transactions.record_income(
                RecordIncomeCommand(
                    account_id=account_id,
                    amount_major="1.00",
                    occurred_on=date(2026, 3, 1),
                )
            )
        assert transactions.history(account_id=account_id) == []
        assert transactions.balance(account_id).amount_minor == 10000
    finally:
        close(connection)


def test_missing_account_raises_not_found(tmp_path: Path) -> None:
    connection, _accounts, transactions = _services(tmp_path)
    try:
        with pytest.raises(NotFoundError):
            transactions.record_expense(
                RecordExpenseCommand(
                    account_id="00000000-0000-0000-0000-000000000001",
                    amount_major="1.00",
                    occurred_on=date(2026, 3, 1),
                )
            )
    finally:
        close(connection)


def test_invalid_amount_does_not_persist(tmp_path: Path) -> None:
    connection, accounts, transactions = _services(tmp_path)
    try:
        account_id = _open_account(accounts)
        with pytest.raises(InvalidMoneyError):
            transactions.record_income(
                RecordIncomeCommand(
                    account_id=account_id,
                    amount_major="1.234",
                    occurred_on=date(2026, 3, 1),
                )
            )
        assert transactions.history() == []
        assert transactions.balance(account_id).amount_minor == 10000
    finally:
        close(connection)


def test_posted_transaction_writes_audit_record(tmp_path: Path) -> None:
    connection, accounts, transactions = _services(tmp_path)
    try:
        account_id = _open_account(accounts)
        posted = transactions.record_income(
            RecordIncomeCommand(
                account_id=account_id,
                amount_major="8.00",
                occurred_on=date(2026, 3, 1),
            )
        )
        row = connection.execute(
            "SELECT action, entity_id, previous_state, new_state FROM ledger_audit"
        ).fetchone()
        assert row is not None
        assert row[0] == "created"
        assert row[1] == str(posted.id)
        assert row[2] is None
        assert str(posted.id) in str(row[3])
    finally:
        close(connection)
