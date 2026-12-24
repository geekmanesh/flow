"""SQLite Unit of Work."""

from __future__ import annotations

import sqlite3
from types import TracebackType
from typing import Self

from flow.core.errors import DatabaseError
from flow.infrastructure.database.repositories.accounts import SqliteAccountRepository
from flow.infrastructure.database.repositories.base import SqliteRepository
from flow.infrastructure.database.repositories.settings import SqliteSettingsRepository
from flow.infrastructure.database.repositories.transactions import SqliteTransactionRepository


class SqliteUnitOfWork:
    """Transactional boundary backed by one SQLite connection."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection
        self._repository = SqliteRepository(connection)
        self._accounts = SqliteAccountRepository(connection)
        self._transactions = SqliteTransactionRepository(connection)
        self._settings = SqliteSettingsRepository(connection)
        self._active = False
        self._committed = False

    @property
    def connection(self) -> sqlite3.Connection:
        return self._connection

    @property
    def repository(self) -> SqliteRepository:
        return self._repository

    @property
    def accounts(self) -> SqliteAccountRepository:
        return self._accounts

    @property
    def transactions(self) -> SqliteTransactionRepository:
        return self._transactions

    @property
    def settings(self) -> SqliteSettingsRepository:
        return self._settings

    def __enter__(self) -> Self:
        if self._active:
            raise DatabaseError("A unit of work is already active.")
        try:
            self._connection.execute("BEGIN")
        except sqlite3.Error as exc:
            raise DatabaseError("The database transaction could not be started.") from exc
        self._active = True
        self._committed = False
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        if self._active:
            self.rollback()

    def commit(self) -> None:
        if not self._active:
            raise DatabaseError("Cannot commit because no transaction is active.")
        try:
            self._connection.execute("COMMIT")
        except sqlite3.Error as exc:
            raise DatabaseError("The database transaction could not be committed.") from exc
        self._committed = True
        self._active = False

    def rollback(self) -> None:
        if not self._active:
            return
        try:
            self._connection.execute("ROLLBACK")
        except sqlite3.Error as exc:
            raise DatabaseError("The database transaction could not be rolled back.") from exc
        self._committed = False
        self._active = False
