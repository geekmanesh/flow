"""Account persistence ports."""

from __future__ import annotations

from typing import Protocol

from flow.core.identity import EntityId
from flow.core.interfaces.unit_of_work import UnitOfWork
from flow.domain.accounts import Account


class AccountRepository(Protocol):
    """Persistence port for accounts."""

    def get(self, account_id: EntityId) -> Account | None:
        """Return an account, or None when it does not exist."""

    def add(self, account: Account) -> None:
        """Persist a new account."""

    def save(self, account: Account) -> None:
        """Persist changes to an existing account."""

    def list(self, *, include_archived: bool = False) -> list[Account]:
        """Return accounts ordered by name."""


class AccountsUnitOfWork(UnitOfWork, Protocol):
    """Unit of work that exposes the account repository."""

    @property
    def accounts(self) -> AccountRepository:
        """Account repository bound to this unit of work."""


class AccountsUnitOfWorkFactory(Protocol):
    """Creates a fresh unit of work for one use case."""

    def __call__(self) -> AccountsUnitOfWork:
        """Return a new unit of work."""
