"""Entity identity conventions."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID, uuid4

from flow.core.errors import ValidationError


@dataclass(frozen=True, slots=True)
class EntityId:
    """Stable identifier for a domain entity."""

    value: UUID

    def __post_init__(self) -> None:
        if not isinstance(self.value, UUID):
            raise ValidationError("Entity identity must be a UUID.")

    @classmethod
    def new(cls) -> EntityId:
        """Create a new random identity."""
        return cls(uuid4())

    @classmethod
    def from_string(cls, value: str) -> EntityId:
        """Parse an identity from its canonical string form."""
        try:
            return cls(UUID(value))
        except (TypeError, ValueError) as exc:
            raise ValidationError("Entity identity is not a valid UUID.") from exc

    def __str__(self) -> str:
        return str(self.value)
