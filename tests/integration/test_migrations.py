from pathlib import Path

import pytest

from flow.core.errors import DatabaseError
from flow.infrastructure.database.connection import close, connect
from flow.infrastructure.database.migrations.runner import apply_migrations, current_version
from flow.infrastructure.database.migrations.types import Migration
from flow.infrastructure.database.migrations.versions import MIGRATIONS


def test_fresh_database_receives_initial_schema(tmp_path: Path) -> None:
    connection = connect(tmp_path / "flow.db")
    try:
        version = apply_migrations(connection)
        tables = {
            row[0]
            for row in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
        }
        assert version == 3
        assert current_version(connection) == 3
        assert "schema_migrations" in tables
        assert "app_settings" in tables
        assert "accounts" in tables
        assert "transactions" in tables
        assert "transaction_tags" in tables
        assert "ledger_audit" in tables
    finally:
        close(connection)


def test_migrations_are_idempotent(tmp_path: Path) -> None:
    connection = connect(tmp_path / "flow.db")
    try:
        apply_migrations(connection)
        connection.execute(
            "INSERT INTO app_settings (key, value) VALUES (?, ?)",
            ("default_currency", "IRR"),
        )
        apply_migrations(connection)
        row = connection.execute(
            "SELECT value FROM app_settings WHERE key = ?",
            ("default_currency",),
        ).fetchone()
        assert row is not None
        assert row[0] == "IRR"
        assert current_version(connection) == 3
    finally:
        close(connection)


def test_failed_migration_rolls_back(tmp_path: Path) -> None:
    def broken(connection: object) -> None:
        raise RuntimeError("broken migration")

    connection = connect(tmp_path / "flow.db")
    try:
        apply_migrations(connection)
        broken_migration = Migration(version=4, name="broken", apply=broken)  # type: ignore[arg-type]
        with pytest.raises(DatabaseError, match="Migration 4 failed"):
            apply_migrations(connection, migrations=(*MIGRATIONS, broken_migration))
        assert current_version(connection) == 3
        tables = {
            row[0]
            for row in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
        }
        assert "app_settings" in tables
    finally:
        close(connection)


def test_newer_schema_is_rejected(tmp_path: Path) -> None:
    connection = connect(tmp_path / "flow.db")
    try:
        apply_migrations(connection)
        connection.execute(
            """
            INSERT INTO schema_migrations (version, name, applied_at)
            VALUES (?, ?, ?)
            """,
            (99, "future", "2026-01-01T00:00:00+00:00"),
        )
        with pytest.raises(DatabaseError, match="newer"):
            apply_migrations(connection)
    finally:
        close(connection)


def test_existing_database_is_backed_up_before_migration(tmp_path: Path) -> None:
    database = tmp_path / "flow.db"
    backup_dir = tmp_path / "backups"
    connection = connect(database)
    try:
        apply_migrations(connection)
        connection.execute(
            "INSERT INTO app_settings (key, value) VALUES (?, ?)",
            ("theme", "dark"),
        )

        def add_marker(conn: object) -> None:
            conn.execute("CREATE TABLE migration_marker (id INTEGER PRIMARY KEY)")  # type: ignore[attr-defined]

        apply_migrations(
            connection,
            migrations=(
                *MIGRATIONS,
                Migration(version=4, name="marker", apply=add_marker),  # type: ignore[arg-type]
            ),
            database_path=database,
            backup_dir=backup_dir,
        )
        backups = list(backup_dir.glob("pre-migration-*.db"))
        assert len(backups) == 1

        restored = connect(backups[0])
        try:
            row = restored.execute(
                "SELECT value FROM app_settings WHERE key = ?",
                ("theme",),
            ).fetchone()
            assert row is not None
            assert row[0] == "dark"
        finally:
            close(restored)
    finally:
        close(connection)
