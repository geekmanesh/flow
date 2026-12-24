from pathlib import Path

from flow.infrastructure.database.initialize import initialize_storage
from flow.infrastructure.database.migrations.runner import current_version
from flow.infrastructure.paths import database_path


def test_initialize_storage_creates_migrated_database(isolate_user_directories: Path) -> None:
    storage = initialize_storage()
    try:
        assert storage.path == database_path()
        assert storage.path.parent == isolate_user_directories
        assert storage.path.exists()
        assert current_version(storage.connection) == 3
        row = storage.connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name = ?",
            ("app_settings",),
        ).fetchone()
        assert row is not None
    finally:
        storage.close()


def test_initialize_storage_is_safe_to_run_twice(isolate_user_directories: Path) -> None:
    first = initialize_storage()
    first.connection.execute(
        "INSERT INTO app_settings (key, value) VALUES (?, ?)",
        ("default_currency", "IRR"),
    )
    first.close()

    second = initialize_storage()
    try:
        row = second.connection.execute(
            "SELECT value FROM app_settings WHERE key = ?",
            ("default_currency",),
        ).fetchone()
        assert isolate_user_directories.exists()
        assert row is not None
        assert row[0] == "IRR"
        assert current_version(second.connection) == 3
    finally:
        second.close()
