import sqlite3
from datetime import date
from pathlib import Path

from flow.application.accounts.commands import CreateAccountCommand
from flow.application.accounts.use_cases import AccountService
from flow.application.transactions.commands import (
    EditTransactionCommand,
    RecordExpenseCommand,
    RecordIncomeCommand,
    TransferCommand,
)
from flow.application.transactions.use_cases import TransactionService
from flow.core.clock import SystemClock
from flow.domain.accounts import AccountType
from flow.infrastructure.database.connection import close, connect
from flow.infrastructure.database.factory import sqlite_uow_factory
from flow.infrastructure.database.migrations.runner import apply_migrations


def _services(tmp_path: Path) -> tuple[sqlite3.Connection, AccountService, TransactionService]:
    connection = connect(tmp_path / "flow.db")
    apply_migrations(connection)
    factory = sqlite_uow_factory(connection)
    clock = SystemClock()
    return connection, AccountService(factory, clock), TransactionService(factory, clock)


def _open_account(accounts: AccountService, name: str, opening: str) -> str:
    created = accounts.create(
        CreateAccountCommand(
            name=name,
            account_type=AccountType.CASH,
            currency_code="USD",
            opening_balance_major=opening,
        )
    )
    return str(created.id)


def test_income_expense_and_transfer_preserve_wealth_identity(tmp_path: Path) -> None:
    connection, accounts, transactions = _services(tmp_path)
    try:
        cash_id = _open_account(accounts, "Cash", "80.00")
        bank_id = _open_account(accounts, "Bank", "20.00")
        transactions.record_income(
            RecordIncomeCommand(
                account_id=cash_id,
                amount_major="25.00",
                occurred_on=date(2026, 3, 1),
            )
        )
        transactions.record_expense(
            RecordExpenseCommand(
                account_id=bank_id,
                amount_major="5.00",
                occurred_on=date(2026, 3, 2),
            )
        )
        transactions.transfer(
            TransferCommand(
                source_account_id=cash_id,
                destination_account_id=bank_id,
                amount_major="30.00",
                occurred_on=date(2026, 3, 3),
            )
        )
        cash_balance = transactions.balance(cash_id)
        bank_balance = transactions.balance(bank_id)
        posted = transactions.history()
        income_total = sum(tx.amount.amount_minor for tx in posted if tx.counts_as_income)
        expense_total = sum(tx.amount.amount_minor for tx in posted if tx.counts_as_expense)
        assert cash_balance.amount_minor == 7500
        assert bank_balance.amount_minor == 4500
        assert (cash_balance + bank_balance).amount_minor == 10000 + income_total - expense_total
        assert income_total == 2500
        assert expense_total == 500
    finally:
        close(connection)


def test_voided_transfer_restores_both_account_balances(tmp_path: Path) -> None:
    connection, accounts, transactions = _services(tmp_path)
    try:
        cash_id = _open_account(accounts, "Cash", "80.00")
        bank_id = _open_account(accounts, "Bank", "20.00")
        transfer = transactions.transfer(
            TransferCommand(
                source_account_id=cash_id,
                destination_account_id=bank_id,
                amount_major="30.00",
                occurred_on=date(2026, 3, 3),
            )
        )
        transactions.void(str(transfer.id))
        assert transactions.balance(cash_id).amount_minor == 8000
        assert transactions.balance(bank_id).amount_minor == 2000
        assert len(transactions.history()) == 1
    finally:
        close(connection)


def test_edited_transfer_updates_both_sides_equally(tmp_path: Path) -> None:
    connection, accounts, transactions = _services(tmp_path)
    try:
        cash_id = _open_account(accounts, "Cash", "80.00")
        bank_id = _open_account(accounts, "Bank", "20.00")
        transfer = transactions.transfer(
            TransferCommand(
                source_account_id=cash_id,
                destination_account_id=bank_id,
                amount_major="30.00",
                occurred_on=date(2026, 3, 3),
            )
        )
        transactions.edit(
            EditTransactionCommand(
                transaction_id=str(transfer.id),
                amount_major="10.00",
                occurred_on=date(2026, 3, 3),
                description="Smaller transfer",
            )
        )
        cash_balance = transactions.balance(cash_id)
        bank_balance = transactions.balance(bank_id)
        assert cash_balance.amount_minor == 7000
        assert bank_balance.amount_minor == 3000
        assert (cash_balance + bank_balance).amount_minor == 10000
    finally:
        close(connection)
