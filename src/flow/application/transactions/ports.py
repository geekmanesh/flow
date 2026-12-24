"""Transaction persistence ports."""

from __future__ import annotations

from datetime import date, datetime
from typing import Protocol

from flow.application.accounts.ports import AccountRepository
from flow.core.identity import EntityId
from flow.core.interfaces.unit_of_work import UnitOfWork
from flow.domain.transactions import LedgerTransaction, TransactionType


class TransactionRepository(Protocol):
    """Persistence port for ledger transactions."""

    def get(self, transaction_id: EntityId) -> LedgerTransaction | None:
        """Return a transaction, or None when it does not exist."""

    def add(self, transaction: LedgerTransaction) -> None:
        """Persist a new transaction and its audit record."""

    def save(
        self,
        transaction: LedgerTransaction,
        *,
        occurred_at: datetime,
        action: str = "updated",
    ) -> None:
        """Persist a correction and its audit record."""

    def list(
        self,
        *,
        account_id: EntityId | None = None,
        transaction_type: TransactionType | None = None,
        start: date | None = None,
        end: date | None = None,
        include_voided: bool = True,
    ) -> list[LedgerTransaction]:
        """Return transactions matching the given filters."""


class LedgerUnitOfWork(UnitOfWork, Protocol):
    """Unit of work for account and ledger operations."""

    @property
    def accounts(self) -> AccountRepository:
        """Account repository bound to this unit of work."""

    @property
    def transactions(self) -> TransactionRepository:
        """Transaction repository bound to this unit of work."""


class LedgerUnitOfWorkFactory(Protocol):
    """Creates a fresh ledger unit of work."""

    def __call__(self) -> LedgerUnitOfWork:
        """Return a new unit of work."""
