"""Repository port."""

from __future__ import annotations

from typing import Protocol, TypeVar

from flow.core.identity import EntityId

EntityT = TypeVar("EntityT")


class Repository(Protocol[EntityT]):
    """Persistence port for a single aggregate type."""

    def get(self, entity_id: EntityId) -> EntityT | None:
        """Return the aggregate, or None when it does not exist."""

    def add(self, entity: EntityT) -> None:
        """Persist a new aggregate."""

    def save(self, entity: EntityT) -> None:
        """Persist changes to an existing aggregate."""
