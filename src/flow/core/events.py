"""Domain event conventions."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from flow.core.errors import ValidationError
from flow.core.identity import EntityId


@dataclass(frozen=True, slots=True)
class DomainEvent:
    """A fact that already happened inside the domain."""

    event_id: EntityId
    occurred_at: datetime
    aggregate_id: EntityId

    def __post_init__(self) -> None:
        if self.occurred_at.tzinfo is None:
            raise ValidationError("Domain events require a timezone-aware timestamp.")


@dataclass(slots=True)
class EventRecorder:
    """Collects domain events raised by an aggregate during a use case."""

    _events: list[DomainEvent] = field(default_factory=list)

    def record(self, event: DomainEvent) -> None:
        self._events.append(event)

    def pull(self) -> tuple[DomainEvent, ...]:
        events = tuple(self._events)
        self._events.clear()
        return events
