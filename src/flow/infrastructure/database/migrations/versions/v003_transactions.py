"""Create ledger transaction tables."""

from __future__ import annotations

import sqlite3

from flow.infrastructure.database.migrations.types import Migration


def apply(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE transactions (
            id TEXT PRIMARY KEY,
            transaction_type TEXT NOT NULL,
            amount_minor INTEGER NOT NULL,
            currency TEXT NOT NULL,
            source_account_id TEXT REFERENCES accounts(id),
            destination_account_id TEXT REFERENCES accounts(id),
            category_id TEXT,
            contact_id TEXT,
            description TEXT NOT NULL DEFAULT '',
            notes TEXT NOT NULL DEFAULT '',
            occurred_on TEXT NOT NULL,
            created_at TEXT NOT NULL,
            status TEXT NOT NULL CHECK (status IN ('posted', 'voided'))
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE transaction_tags (
            transaction_id TEXT NOT NULL REFERENCES transactions(id),
            tag TEXT NOT NULL,
            PRIMARY KEY (transaction_id, tag)
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE ledger_audit (
            id TEXT PRIMARY KEY,
            entity_type TEXT NOT NULL,
            entity_id TEXT NOT NULL,
            action TEXT NOT NULL,
            previous_state TEXT,
            new_state TEXT,
            occurred_at TEXT NOT NULL
        )
        """
    )
    connection.execute("CREATE INDEX idx_transactions_occurred_on ON transactions (occurred_on)")
    connection.execute("CREATE INDEX idx_transactions_type ON transactions (transaction_type)")
    connection.execute("CREATE INDEX idx_transactions_status ON transactions (status)")
    connection.execute("CREATE INDEX idx_transactions_source ON transactions (source_account_id)")
    connection.execute(
        "CREATE INDEX idx_transactions_destination ON transactions (destination_account_id)"
    )
    connection.execute("CREATE INDEX idx_ledger_audit_entity ON ledger_audit (entity_id)")


MIGRATION = Migration(version=3, name="transactions", apply=apply)
