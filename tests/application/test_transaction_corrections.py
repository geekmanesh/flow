import json
import sqlite3
from datetime import date
from pathlib import Path

import pytest

from flow.application.accounts.commands import CreateAccountCommand
from flow.application.accounts.use_cases import AccountService
from flow.application.transactions.commands import (
    EditTransactionCommand,
    RecordExpenseCommand,
    RecordIncomeCommand,
)
from flow.application.transactions.use_cases import TransactionService
from flow.core.clock import SystemClock
from flow.core.errors import InvariantViolation, NotFoundError
from flow.domain.accounts import AccountType
from flow.domain.errors import InvalidMoneyError
from flow.domain.transactions import TransactionStatus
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


def test_edit_reverses_previous_balance_effect(tmp_path: Path) -> None:
    connection, accounts, transactions = _services(tmp_path)
    try:
        account_id = _open_account(accounts)
        expense = transactions.record_expense(
            RecordExpenseCommand(
                account_id=account_id,
                amount_major="10.00",
                occurred_on=date(2026, 3, 3),
                description="Groceries",
            )
        )
        edited = transactions.edit(
            EditTransactionCommand(
                transaction_id=str(expense.id),
                amount_major="4.00",
                occurred_on=date(2026, 3, 4),
                description="Corrected groceries",
            )
        )
        assert edited.amount.amount_minor == 400
        assert edited.description == "Corrected groceries"
        assert transactions.balance(account_id).amount_minor == 9600
        stored = transactions.get(str(expense.id))
        assert stored.amount.amount_minor == 400
    finally:
        close(connection)


def test_edit_writes_previous_and_new_audit_state(tmp_path: Path) -> None:
    connection, accounts, transactions = _services(tmp_path)
    try:
        account_id = _open_account(accounts)
        expense = transactions.record_expense(
            RecordExpenseCommand(
                account_id=account_id,
                amount_major="10.00",
                occurred_on=date(2026, 3, 3),
            )
        )
        transactions.edit(
            EditTransactionCommand(
                transaction_id=str(expense.id),
                amount_major="4.00",
                occurred_on=date(2026, 3, 3),
                description="Corrected",
            )
        )
        created = connection.execute(
            "SELECT previous_state, new_state FROM ledger_audit WHERE action = ?",
            ("created",),
        ).fetchone()
        updated = connection.execute(
            "SELECT previous_state, new_state FROM ledger_audit WHERE action = ?",
            ("updated",),
        ).fetchone()
        assert created is not None
        assert updated is not None
        assert created[0] is None
        assert '"amount_minor":1000' in str(updated[0])
        assert '"amount_minor":400' in str(updated[1])
    finally:
        close(connection)


def test_invalid_edit_does_not_change_ledger(tmp_path: Path) -> None:
    connection, accounts, transactions = _services(tmp_path)
    try:
        account_id = _open_account(accounts)
        expense = transactions.record_expense(
            RecordExpenseCommand(
                account_id=account_id,
                amount_major="10.00",
                occurred_on=date(2026, 3, 3),
            )
        )
        with pytest.raises(InvalidMoneyError):
            transactions.edit(
                EditTransactionCommand(
                    transaction_id=str(expense.id),
                    amount_major="1.234",
                    occurred_on=date(2026, 3, 3),
                    description="Broken",
                )
            )
        stored = transactions.get(str(expense.id))
        assert stored.amount.amount_minor == 1000
        assert transactions.balance(account_id).amount_minor == 9000
    finally:
        close(connection)


def test_void_keeps_history_and_restores_balance(tmp_path: Path) -> None:
    connection, accounts, transactions = _services(tmp_path)
    try:
        account_id = _open_account(accounts)
        expense = transactions.record_expense(
            RecordExpenseCommand(
                account_id=account_id,
                amount_major="10.00",
                occurred_on=date(2026, 3, 3),
            )
        )
        voided = transactions.void(str(expense.id))
        history = transactions.history(account_id=account_id)
        assert voided.status is TransactionStatus.VOIDED
        assert voided.counts_as_expense is False
        assert len(history) == 1
        assert history[0].status is TransactionStatus.VOIDED
        assert transactions.balance(account_id).amount_minor == 10000
        row = connection.execute(
            "SELECT action FROM ledger_audit WHERE action = ?",
            ("voided",),
        ).fetchone()
        assert row is not None
    finally:
        close(connection)


def test_voided_transaction_cannot_be_edited_or_voided_again(tmp_path: Path) -> None:
    connection, accounts, transactions = _services(tmp_path)
    try:
        account_id = _open_account(accounts)
        income = transactions.record_income(
            RecordIncomeCommand(
                account_id=account_id,
                amount_major="5.00",
                occurred_on=date(2026, 3, 1),
            )
        )
        transactions.void(str(income.id))
        with pytest.raises(InvariantViolation, match="cannot be edited"):
            transactions.edit(
                EditTransactionCommand(
                    transaction_id=str(income.id),
                    amount_major="6.00",
                    occurred_on=date(2026, 3, 1),
                    description="Nope",
                )
            )
        with pytest.raises(InvariantViolation, match="already voided"):
            transactions.void(str(income.id))
        assert transactions.balance(account_id).amount_minor == 10000
    finally:
        close(connection)


def test_missing_transaction_raises_not_found(tmp_path: Path) -> None:
    connection, _accounts, transactions = _services(tmp_path)
    try:
        with pytest.raises(NotFoundError, match="Transaction"):
            transactions.get("00000000-0000-0000-0000-000000000001")
        with pytest.raises(NotFoundError, match="Transaction"):
            transactions.void("00000000-0000-0000-0000-000000000001")
    finally:
        close(connection)


def test_edit_cannot_move_onto_archived_account(tmp_path: Path) -> None:
    connection, accounts, transactions = _services(tmp_path)
    try:
        cash_id = _open_account(accounts, "Cash")
        bank_id = _open_account(accounts, "Bank")
        expense = transactions.record_expense(
            RecordExpenseCommand(
                account_id=cash_id,
                amount_major="10.00",
                occurred_on=date(2026, 3, 3),
            )
        )
        accounts.archive(bank_id)
        with pytest.raises(InvariantViolation, match="Archived"):
            transactions.edit(
                EditTransactionCommand(
                    transaction_id=str(expense.id),
                    amount_major="10.00",
                    occurred_on=date(2026, 3, 3),
                    description="Moved",
                    source_account_id=bank_id,
                )
            )
        stored = transactions.get(str(expense.id))
        assert stored.source_account_id is not None
        assert str(stored.source_account_id) == cash_id
        assert transactions.balance(cash_id).amount_minor == 9000
        assert transactions.balance(bank_id).amount_minor == 10000
    finally:
        close(connection)


def test_text_only_edit_keeps_previous_text_in_audit(tmp_path: Path) -> None:
    connection, accounts, transactions = _services(tmp_path)
    try:
        expense = transactions.record_expense(
            RecordExpenseCommand(
                account_id=_open_account(accounts),
                amount_major="10.00",
                occurred_on=date(2026, 3, 3),
                description="Groceries",
                notes="Old note",
            )
        )
        transactions.edit(
            EditTransactionCommand(
                transaction_id=str(expense.id),
                amount_major="10.00",
                occurred_on=date(2026, 3, 3),
                description="Dinner",
                notes="New note",
            )
        )
        row = connection.execute(
            "SELECT previous_state, new_state FROM ledger_audit WHERE action = 'updated'"
        ).fetchone()
        previous, new = json.loads(row[0]), json.loads(row[1])
        assert (previous["description"], previous["notes"]) == ("Groceries", "Old note")
        assert (new["description"], new["notes"]) == ("Dinner", "New note")
    finally:
        close(connection)
