"""SQLite settings repository."""

from __future__ import annotations

import sqlite3

from flow.infrastructure.database.repositories.base import SqliteRepository


class SqliteSettingsRepository:
    """Persist key-value application settings in SQLite."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        self._db = SqliteRepository(connection)

    def get(self, key: str) -> str | None:
        row = self._db.fetch_one(
            "SELECT value FROM app_settings WHERE key = ?",
            (key,),
        )
        if row is None:
            return None
        return str(row["value"])

    def set(self, key: str, value: str) -> None:
        self._db.execute(
            """
            INSERT INTO app_settings (key, value) VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """,
            (key, value),
        )
