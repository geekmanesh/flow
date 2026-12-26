import sqlite3
from pathlib import Path

import pytest

from flow.application.settings.use_cases import SettingsService
from flow.core.errors import ValidationError
from flow.infrastructure.database.connection import close, connect
from flow.infrastructure.database.factory import sqlite_uow_factory
from flow.infrastructure.database.migrations.runner import apply_migrations


def _service(tmp_path: Path) -> tuple[sqlite3.Connection, SettingsService]:
    connection = connect(tmp_path / "flow.db")
    apply_migrations(connection)
    return connection, SettingsService(sqlite_uow_factory(connection))


def test_settings_default_to_dark_theme_and_irr(tmp_path: Path) -> None:
    connection, service = _service(tmp_path)
    try:
        assert service.theme() == "dark"
        assert service.default_currency() == "IRR"
        assert service.ui_scale() == 100
    finally:
        close(connection)


def test_settings_persist_theme_and_currency(tmp_path: Path) -> None:
    connection, service = _service(tmp_path)
    try:
        assert service.set_theme("light") == "light"
        assert service.set_default_currency("usd") == "USD"
        assert service.theme() == "light"
        assert service.default_currency() == "USD"
    finally:
        close(connection)


def test_settings_reject_unknown_theme(tmp_path: Path) -> None:
    connection, service = _service(tmp_path)
    try:
        with pytest.raises(ValidationError, match="Theme"):
            service.set_theme("neon")
        assert service.theme() == "dark"
    finally:
        close(connection)


def test_settings_persist_and_reject_ui_scale(tmp_path: Path) -> None:
    connection, service = _service(tmp_path)
    try:
        assert service.set_ui_scale(125) == 125
        assert service.ui_scale() == 125
        with pytest.raises(ValidationError, match="scale"):
            service.set_ui_scale(250)
        assert service.ui_scale() == 125
    finally:
        close(connection)
