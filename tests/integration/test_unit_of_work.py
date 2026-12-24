import sqlite3
from pathlib import Path

import pytest

from flow.core.errors import DatabaseError
from flow.infrastructure.database.connection import close, connect
from flow.infrastructure.database.migrations.runner import apply_migrations
from flow.infrastructure.database.unit_of_work import SqliteUnitOfWork


def _open(tmp_path: Path) -> tuple[sqlite3.Connection, SqliteUnitOfWork]:
    connection = connect(tmp_path / "flow.db")
    apply_migrations(connection)
    return connection, SqliteUnitOfWork(connection)


def test_commit_persists_changes(tmp_path: Path) -> None:
    connection, unit_of_work = _open(tmp_path)
    try:
        with unit_of_work:
            unit_of_work.repository.execute(
                "INSERT INTO app_settings (key, value) VALUES (?, ?)",
                ("default_currency", "EUR"),
            )
            unit_of_work.commit()

        row = connection.execute(
            "SELECT value FROM app_settings WHERE key = ?",
            ("default_currency",),
        ).fetchone()
        assert row is not None
        assert row[0] == "EUR"
    finally:
        close(connection)


def test_exit_without_commit_rolls_back(tmp_path: Path) -> None:
    connection, unit_of_work = _open(tmp_path)
    try:
        with unit_of_work:
            unit_of_work.repository.execute(
                "INSERT INTO app_settings (key, value) VALUES (?, ?)",
                ("theme", "dark"),
            )

        row = connection.execute(
            "SELECT value FROM app_settings WHERE key = ?",
            ("theme",),
        ).fetchone()
        assert row is None
    finally:
        close(connection)


def test_error_rolls_back_uncommitted_changes(tmp_path: Path) -> None:
    connection, unit_of_work = _open(tmp_path)
    try:
        with pytest.raises(RuntimeError, match="boom"), unit_of_work:
            unit_of_work.repository.execute(
                "INSERT INTO app_settings (key, value) VALUES (?, ?)",
                ("theme", "light"),
            )
            raise RuntimeError("boom")

        row = connection.execute(
            "SELECT value FROM app_settings WHERE key = ?",
            ("theme",),
        ).fetchone()
        assert row is None
    finally:
        close(connection)


def test_nested_unit_of_work_is_rejected(tmp_path: Path) -> None:
    connection, unit_of_work = _open(tmp_path)
    try:
        with unit_of_work:
            with pytest.raises(DatabaseError, match="already active"):
                unit_of_work.__enter__()
            unit_of_work.commit()
    finally:
        close(connection)
