from datetime import UTC, datetime

import pytest

from flow.core.clock import SystemClock
from flow.core.errors import ValidationError
from flow.core.events import DomainEvent, EventRecorder
from flow.core.identity import EntityId


def test_system_clock_returns_utc() -> None:
    instant = SystemClock().now()
    assert instant.tzinfo is UTC


def test_domain_event_requires_timezone() -> None:
    with pytest.raises(ValidationError, match="timezone-aware"):
        DomainEvent(
            event_id=EntityId.new(),
            occurred_at=datetime(2026, 1, 1, 12, 0, 0),
            aggregate_id=EntityId.new(),
        )


def test_event_recorder_pulls_and_clears() -> None:
    recorder = EventRecorder()
    event = DomainEvent(
        event_id=EntityId.new(),
        occurred_at=datetime(2026, 1, 1, 12, 0, 0, tzinfo=UTC),
        aggregate_id=EntityId.new(),
    )
    recorder.record(event)

    pulled = recorder.pull()
    assert pulled == (event,)
    assert recorder.pull() == ()
