import sqlite3
from pathlib import Path

import pytest

from flow.core.errors import DatabaseError
from flow.infrastructure.database.connection import close, connect
from flow.infrastructure.database.integrity import check_integrity
from flow.infrastructure.paths import cache_dir, config_dir, data_dir, database_path


def test_connect_enables_foreign_keys_and_busy_timeout(tmp_path: Path) -> None:
    connection = connect(tmp_path / "flow.db")
    try:
        foreign_keys = connection.execute("PRAGMA foreign_keys").fetchone()
        busy_timeout = connection.execute("PRAGMA busy_timeout").fetchone()
        journal_mode = connection.execute("PRAGMA journal_mode").fetchone()
        assert foreign_keys is not None and int(foreign_keys[0]) == 1
        assert busy_timeout is not None and int(busy_timeout[0]) == 5000
        assert journal_mode is not None and str(journal_mode[0]).lower() == "wal"
        check_integrity(connection)
    finally:
        close(connection)


def test_memory_database_skips_wal() -> None:
    connection = connect(":memory:")
    try:
        journal_mode = connection.execute("PRAGMA journal_mode").fetchone()
        assert journal_mode is not None
        check_integrity(connection)
    finally:
        close(connection)


def test_foreign_keys_are_enforced(tmp_path: Path) -> None:
    connection = connect(tmp_path / "flow.db")
    try:
        connection.execute("CREATE TABLE parent (id INTEGER PRIMARY KEY)")
        connection.execute(
            "CREATE TABLE child (id INTEGER PRIMARY KEY, parent_id INTEGER NOT NULL "
            "REFERENCES parent(id))"
        )
        with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY"):
            connection.execute("INSERT INTO child (id, parent_id) VALUES (1, 99)")
    finally:
        close(connection)


def test_xdg_paths_use_overrides(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("FLOW_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("FLOW_CONFIG_DIR", str(tmp_path / "config"))
    monkeypatch.setenv("FLOW_CACHE_DIR", str(tmp_path / "cache"))

    assert data_dir() == tmp_path / "data"
    assert config_dir() == tmp_path / "config"
    assert cache_dir() == tmp_path / "cache"
    assert database_path() == tmp_path / "data" / "flow.db"


def test_missing_parent_directory_raises_database_error(tmp_path: Path) -> None:
    missing = tmp_path / "missing" / "flow.db"
    with pytest.raises(DatabaseError, match="could not be opened"):
        connect(missing)
