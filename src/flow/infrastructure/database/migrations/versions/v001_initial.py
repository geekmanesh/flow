"""Initial schema for application settings."""

from __future__ import annotations

import sqlite3

from flow.infrastructure.database.migrations.types import Migration


def apply(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE app_settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        """
    )


MIGRATION = Migration(version=1, name="initial_settings", apply=apply)
