from datetime import date
from pathlib import Path

from flow.application.accounts.commands import CreateAccountCommand
from flow.application.accounts.use_cases import AccountService
from flow.application.transactions.commands import RecordIncomeCommand
from flow.application.transactions.use_cases import TransactionService
from flow.core.clock import SystemClock
from flow.domain.accounts import AccountType
from flow.infrastructure.database.connection import close, connect
from flow.infrastructure.database.factory import sqlite_uow_factory
from flow.infrastructure.database.migrations.runner import apply_migrations


def test_list_balances_returns_ledger_derived_amounts(tmp_path: Path) -> None:
    connection = connect(tmp_path / "flow.db")
    apply_migrations(connection)
    factory = sqlite_uow_factory(connection)
    clock = SystemClock()
    accounts = AccountService(factory, clock)
    transactions = TransactionService(factory, clock)
    try:
        created = accounts.create(
            CreateAccountCommand(
                name="Wallet",
                account_type=AccountType.WALLET,
                currency_code="EUR",
                opening_balance_major="10.00",
            )
        )
        transactions.record_income(
            RecordIncomeCommand(
                account_id=str(created.id),
                amount_major="2.50",
                occurred_on=date(2026, 4, 1),
            )
        )
        balances = transactions.list_balances()
        assert len(balances) == 1
        assert balances[0][0].name == "Wallet"
        assert balances[0][1].amount_minor == 1250
    finally:
        close(connection)
