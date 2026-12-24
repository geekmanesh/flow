"""SQLite connection management."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from flow.core.errors import DatabaseError

BUSY_TIMEOUT_MS = 5000


def connect(database: Path | str) -> sqlite3.Connection:
    """Open a SQLite connection with flow's required pragmas.

    The connection uses autocommit mode so callers control transactions
    explicitly with BEGIN, COMMIT, and ROLLBACK.
    """
    try:
        connection = sqlite3.connect(
            database,
            isolation_level=None,
            detect_types=sqlite3.PARSE_DECLTYPES,
        )
    except sqlite3.Error as exc:
        raise DatabaseError("The local database could not be opened.") from exc

    connection.row_factory = sqlite3.Row
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute(f"PRAGMA busy_timeout = {BUSY_TIMEOUT_MS}")
        if str(database) != ":memory:":
            connection.execute("PRAGMA journal_mode = WAL")
            connection.execute("PRAGMA synchronous = NORMAL")
    except sqlite3.Error as exc:
        connection.close()
        raise DatabaseError("The local database could not be configured.") from exc
    return connection


def close(connection: sqlite3.Connection) -> None:
    """Close a SQLite connection."""
    try:
        connection.close()
    except sqlite3.Error as exc:
        raise DatabaseError("The local database could not be closed.") from exc
