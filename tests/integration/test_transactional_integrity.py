from pathlib import Path

import pytest

from flow.core.errors import DatabaseError
from flow.infrastructure.backup.sqlite_backup import backup_database
from flow.infrastructure.database.connection import close, connect
from flow.infrastructure.database.integrity import check_integrity
from flow.infrastructure.database.migrations.runner import apply_migrations
from flow.infrastructure.database.unit_of_work import SqliteUnitOfWork


def test_failed_multi_statement_operation_rolls_back_completely(tmp_path: Path) -> None:
    connection = connect(tmp_path / "flow.db")
    apply_migrations(connection)
    unit_of_work = SqliteUnitOfWork(connection)
    try:
        with pytest.raises(DatabaseError, match="statement failed"), unit_of_work:
            unit_of_work.repository.execute(
                "INSERT INTO app_settings (key, value) VALUES (?, ?)",
                ("default_currency", "USD"),
            )
            unit_of_work.repository.execute(
                "INSERT INTO app_settings (key, value) VALUES (?, ?)",
                ("default_currency", "EUR"),
            )
            unit_of_work.commit()

        row = connection.execute(
            "SELECT value FROM app_settings WHERE key = ?",
            ("default_currency",),
        ).fetchone()
        assert row is None
        check_integrity(connection)
    finally:
        close(connection)


def test_repository_uses_bound_parameters(tmp_path: Path) -> None:
    connection = connect(tmp_path / "flow.db")
    apply_migrations(connection)
    unit_of_work = SqliteUnitOfWork(connection)
    try:
        injected = "x'); DROP TABLE app_settings; --"
        with unit_of_work:
            unit_of_work.repository.execute(
                "INSERT INTO app_settings (key, value) VALUES (?, ?)",
                ("note", injected),
            )
            unit_of_work.commit()

        row = connection.execute(
            "SELECT value FROM app_settings WHERE key = ?",
            ("note",),
        ).fetchone()
        tables = {
            item[0]
            for item in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
        }
        assert row is not None
        assert row[0] == injected
        assert "app_settings" in tables
    finally:
        close(connection)


def test_backup_api_produces_a_readable_copy(tmp_path: Path) -> None:
    source_path = tmp_path / "flow.db"
    backup_path = tmp_path / "backup.db"
    connection = connect(source_path)
    apply_migrations(connection)
    try:
        connection.execute(
            "INSERT INTO app_settings (key, value) VALUES (?, ?)",
            ("theme", "system"),
        )
        backup_database(connection, backup_path)
    finally:
        close(connection)

    restored = connect(backup_path)
    try:
        row = restored.execute(
            "SELECT value FROM app_settings WHERE key = ?",
            ("theme",),
        ).fetchone()
        assert row is not None
        assert row[0] == "system"
        check_integrity(restored)
    finally:
        close(restored)


def test_integrity_check_detects_disabled_foreign_keys(tmp_path: Path) -> None:
    connection = connect(tmp_path / "flow.db")
    try:
        connection.execute("PRAGMA foreign_keys = OFF")
        with pytest.raises(DatabaseError, match="Foreign key enforcement is disabled"):
            check_integrity(connection)
    finally:
        close(connection)
