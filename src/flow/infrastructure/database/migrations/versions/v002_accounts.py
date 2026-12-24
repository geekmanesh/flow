"""Create the accounts table."""

from __future__ import annotations

import sqlite3

from flow.infrastructure.database.migrations.types import Migration


def apply(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE accounts (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            account_type TEXT NOT NULL,
            currency TEXT NOT NULL,
            opening_balance_minor INTEGER NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            archived INTEGER NOT NULL DEFAULT 0 CHECK (archived IN (0, 1))
        )
        """
    )
    connection.execute("CREATE INDEX idx_accounts_archived ON accounts (archived)")
    connection.execute("CREATE INDEX idx_accounts_currency ON accounts (currency)")


MIGRATION = Migration(version=2, name="accounts", apply=apply)
