"""SQLite backup API wrapper."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from flow.core.errors import DatabaseError
from flow.infrastructure.database.connection import close, connect
from flow.infrastructure.paths import ensure_directory


def backup_database(source: sqlite3.Connection, destination: Path) -> Path:
    """Copy a live database to ``destination`` using SQLite's backup API."""
    ensure_directory(destination.parent)
    destination_connection = connect(destination)
    try:
        source.backup(destination_connection)
    except sqlite3.Error as exc:
        raise DatabaseError("The database backup could not be created.") from exc
    finally:
        close(destination_connection)
    return destination
