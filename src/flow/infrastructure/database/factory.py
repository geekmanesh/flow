"""Factories for SQLite-backed application ports."""

from __future__ import annotations

import sqlite3
from collections.abc import Callable

from flow.infrastructure.database.unit_of_work import SqliteUnitOfWork


def sqlite_uow_factory(
    connection: sqlite3.Connection,
) -> Callable[[], SqliteUnitOfWork]:
    """Return a factory that creates units of work on ``connection``."""

    def factory() -> SqliteUnitOfWork:
        return SqliteUnitOfWork(connection)

    return factory
