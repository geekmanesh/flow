"""Apply pending schema migrations transactionally."""

from __future__ import annotations

import sqlite3
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

from flow.core.errors import DatabaseError
from flow.infrastructure.backup.sqlite_backup import backup_database
from flow.infrastructure.database.integrity import check_integrity
from flow.infrastructure.database.migrations.types import Migration
from flow.infrastructure.database.migrations.versions import MIGRATIONS

MIGRATIONS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS schema_migrations (
    version INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    applied_at TEXT NOT NULL
)
"""


def current_version(connection: sqlite3.Connection) -> int:
    """Return the highest applied schema version, or 0 for a new database."""
    _ensure_migrations_table(connection)
    row = connection.execute("SELECT MAX(version) FROM schema_migrations").fetchone()
    if row is None or row[0] is None:
        return 0
    return int(row[0])


def apply_migrations(
    connection: sqlite3.Connection,
    *,
    migrations: Sequence[Migration] = MIGRATIONS,
    database_path: Path | None = None,
    backup_dir: Path | None = None,
) -> int:
    """Apply pending migrations and return the resulting schema version.

    Existing databases are backed up before the first pending migration.
    A failed migration rolls back and leaves the previous schema in place.
    """
    _ensure_migrations_table(connection)
    version = current_version(connection)
    latest = migrations[-1].version if migrations else 0
    if version > latest:
        raise DatabaseError("The database schema is newer than this version of flow.")

    pending = [migration for migration in migrations if migration.version > version]
    _validate_sequence(migrations, version)

    if pending and version > 0 and database_path is not None and backup_dir is not None:
        stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        backup_database(connection, backup_dir / f"pre-migration-{stamp}.db")

    for migration in pending:
        _apply_one(connection, migration)

    check_integrity(connection)
    return current_version(connection)


def _ensure_migrations_table(connection: sqlite3.Connection) -> None:
    try:
        connection.execute(MIGRATIONS_TABLE_SQL)
    except sqlite3.Error as exc:
        raise DatabaseError("The migration ledger could not be prepared.") from exc


def _validate_sequence(migrations: Sequence[Migration], current: int) -> None:
    expected = current + 1
    for migration in migrations:
        if migration.version <= current:
            continue
        if migration.version != expected:
            raise DatabaseError("A required database migration is missing.")
        expected += 1


def _apply_one(connection: sqlite3.Connection, migration: Migration) -> None:
    try:
        connection.execute("BEGIN")
        migration.apply(connection)
        connection.execute(
            """
            INSERT INTO schema_migrations (version, name, applied_at)
            VALUES (?, ?, ?)
            """,
            (migration.version, migration.name, datetime.now(UTC).isoformat()),
        )
        connection.execute("COMMIT")
    except Exception as exc:
        connection.execute("ROLLBACK")
        raise DatabaseError(f"Migration {migration.version} failed.") from exc
