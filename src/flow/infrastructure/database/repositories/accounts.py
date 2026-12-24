"""SQLite account repository."""

from __future__ import annotations

import sqlite3
from datetime import datetime

from flow.core.errors import DatabaseError
from flow.core.identity import EntityId
from flow.domain.accounts import Account, AccountType
from flow.domain.currency import Currency
from flow.domain.money import Money
from flow.infrastructure.database.repositories.base import SqliteRepository


class SqliteAccountRepository:
    """Persist accounts in SQLite."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        self._db = SqliteRepository(connection)

    def get(self, account_id: EntityId) -> Account | None:
        row = self._db.fetch_one("SELECT * FROM accounts WHERE id = ?", (str(account_id),))
        if row is None:
            return None
        return _to_account(row)

    def add(self, account: Account) -> None:
        self._db.execute(
            """
            INSERT INTO accounts (
                id, name, account_type, currency, opening_balance_minor,
                description, created_at, archived
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            _account_params(account),
        )

    def save(self, account: Account) -> None:
        cursor = self._db.execute(
            """
            UPDATE accounts
            SET name = ?, account_type = ?, currency = ?, opening_balance_minor = ?,
                description = ?, created_at = ?, archived = ?
            WHERE id = ?
            """,
            (
                account.name,
                account.account_type.value,
                account.currency.code,
                account.opening_balance.amount_minor,
                account.description,
                account.created_at.isoformat(),
                int(account.archived),
                str(account.id),
            ),
        )
        if cursor.rowcount != 1:
            raise DatabaseError("Account could not be updated.")

    def list(self, *, include_archived: bool = False) -> list[Account]:
        if include_archived:
            rows = self._db.fetch_all("SELECT * FROM accounts ORDER BY name COLLATE NOCASE")
        else:
            rows = self._db.fetch_all(
                "SELECT * FROM accounts WHERE archived = 0 ORDER BY name COLLATE NOCASE"
            )
        return [_to_account(row) for row in rows]


def _account_params(account: Account) -> tuple[object, ...]:
    return (
        str(account.id),
        account.name,
        account.account_type.value,
        account.currency.code,
        account.opening_balance.amount_minor,
        account.description,
        account.created_at.isoformat(),
        int(account.archived),
    )


def _to_account(row: sqlite3.Row) -> Account:
    currency = Currency.from_code(str(row["currency"]))
    return Account(
        id=EntityId.from_string(str(row["id"])),
        name=str(row["name"]),
        account_type=AccountType(str(row["account_type"])),
        currency=currency,
        opening_balance=Money.from_minor(int(row["opening_balance_minor"]), currency),
        description=str(row["description"]),
        created_at=datetime.fromisoformat(str(row["created_at"])),
        archived=bool(row["archived"]),
    )
