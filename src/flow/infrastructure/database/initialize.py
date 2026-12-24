"""Open, migrate, and validate the local database."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path

from flow.infrastructure.database.connection import close, connect
from flow.infrastructure.database.integrity import check_integrity
from flow.infrastructure.database.migrations.runner import apply_migrations
from flow.infrastructure.paths import data_dir, database_path, ensure_directory


@dataclass(slots=True)
class Storage:
    """Live database handle owned by the application process."""

    connection: sqlite3.Connection
    path: Path

    def close(self) -> None:
        close(self.connection)


def initialize_storage() -> Storage:
    """Create directories, apply migrations, and validate the database."""
    root = ensure_directory(data_dir())
    path = database_path()
    connection = connect(path)
    try:
        apply_migrations(
            connection,
            database_path=path,
            backup_dir=root / "backups",
        )
        check_integrity(connection)
    except Exception:
        close(connection)
        raise
    return Storage(connection=connection, path=path)
