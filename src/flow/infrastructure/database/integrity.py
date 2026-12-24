"""Database integrity checks."""

from __future__ import annotations

import sqlite3

from flow.core.errors import DatabaseError


def check_integrity(connection: sqlite3.Connection) -> None:
    """Raise DatabaseError when SQLite reports corruption or broken foreign keys."""
    try:
        integrity_rows = connection.execute("PRAGMA integrity_check").fetchall()
        foreign_key_rows = connection.execute("PRAGMA foreign_key_check").fetchall()
        foreign_keys_enabled = connection.execute("PRAGMA foreign_keys").fetchone()
    except sqlite3.Error as exc:
        raise DatabaseError("The local database could not be validated.") from exc

    messages = [str(row[0]) for row in integrity_rows]
    if messages != ["ok"]:
        raise DatabaseError("The local database failed its integrity check.")
    if foreign_key_rows:
        raise DatabaseError("The local database has broken foreign key references.")
    if foreign_keys_enabled is None or int(foreign_keys_enabled[0]) != 1:
        raise DatabaseError("Foreign key enforcement is disabled.")
