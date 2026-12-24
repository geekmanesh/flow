"""Shared SQLite repository helper."""

from __future__ import annotations

import sqlite3
from collections.abc import Sequence
from typing import Any

from flow.core.errors import DatabaseError


class SqliteRepository:
    """Execute parameterized SQL on a shared connection."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection

    def execute(self, sql: str, parameters: Sequence[Any] = ()) -> sqlite3.Cursor:
        try:
            return self._connection.execute(sql, parameters)
        except sqlite3.Error as exc:
            raise DatabaseError("A database statement failed.") from exc

    def fetch_one(self, sql: str, parameters: Sequence[Any] = ()) -> sqlite3.Row | None:
        row = self.execute(sql, parameters).fetchone()
        if row is None:
            return None
        if not isinstance(row, sqlite3.Row):
            raise DatabaseError("The database returned an unexpected row type.")
        return row

    def fetch_all(self, sql: str, parameters: Sequence[Any] = ()) -> list[sqlite3.Row]:
        rows = self.execute(sql, parameters).fetchall()
        return list(rows)
