"""Unit of Work port."""

from __future__ import annotations

from types import TracebackType
from typing import Protocol, Self


class UnitOfWork(Protocol):
    """Transactional boundary for a use case.

    A successful use case commits. Any failure rolls back every change
    made during the operation.
    """

    def __enter__(self) -> Self:
        """Begin the unit of work."""

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Roll back when the block exits with an error."""

    def commit(self) -> None:
        """Persist all changes made in this unit of work."""

    def rollback(self) -> None:
        """Discard all changes made in this unit of work."""
