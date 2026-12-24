import sqlite3
from pathlib import Path

import pytest

from flow.application.accounts.commands import CreateAccountCommand, UpdateAccountCommand
from flow.application.accounts.use_cases import AccountService
from flow.core.clock import SystemClock
from flow.core.errors import NotFoundError, ValidationError
from flow.domain.accounts import AccountType
from flow.infrastructure.database.connection import close, connect
from flow.infrastructure.database.factory import sqlite_uow_factory
from flow.infrastructure.database.migrations.runner import apply_migrations


def _service(tmp_path: Path) -> tuple[sqlite3.Connection, AccountService]:
    connection = connect(tmp_path / "flow.db")
    apply_migrations(connection)
    service = AccountService(sqlite_uow_factory(connection), SystemClock())
    return connection, service


def test_create_and_list_accounts(tmp_path: Path) -> None:
    connection, service = _service(tmp_path)
    try:
        created = service.create(
            CreateAccountCommand(
                name="Cash",
                account_type=AccountType.CASH,
                currency_code="USD",
                opening_balance_major="40.00",
            )
        )
        accounts = service.list()
        assert len(accounts) == 1
        assert accounts[0].id == created.id
        assert accounts[0].opening_balance.amount_minor == 4000
    finally:
        close(connection)


def test_update_and_archive_account(tmp_path: Path) -> None:
    connection, service = _service(tmp_path)
    try:
        created = service.create(
            CreateAccountCommand(
                name="Bank",
                account_type=AccountType.BANK,
                currency_code="EUR",
                opening_balance_major="10.00",
            )
        )
        updated = service.update(
            UpdateAccountCommand(
                account_id=str(created.id),
                name="Checking",
                description="Main account",
            )
        )
        assert updated.name == "Checking"
        service.archive(str(created.id))
        assert service.list() == []
        archived = service.list(include_archived=True)
        assert len(archived) == 1
        assert archived[0].archived is True
    finally:
        close(connection)


def test_create_account_rejects_invalid_amount(tmp_path: Path) -> None:
    connection, service = _service(tmp_path)
    try:
        with pytest.raises(ValidationError):
            service.create(
                CreateAccountCommand(
                    name="Cash",
                    account_type=AccountType.CASH,
                    currency_code="USD",
                    opening_balance_major="1.234",
                )
            )
        assert service.list() == []
    finally:
        close(connection)


def test_missing_account_raises_not_found(tmp_path: Path) -> None:
    connection, service = _service(tmp_path)
    try:
        with pytest.raises(NotFoundError):
            service.get("00000000-0000-0000-0000-000000000001")
    finally:
        close(connection)
