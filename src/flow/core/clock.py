"""Time source used by domain and application code."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Protocol


class Clock(Protocol):
    """Provides the current instant as a timezone-aware UTC datetime."""

    def now(self) -> datetime:
        """Return the current UTC time."""


class SystemClock:
    """Clock backed by the operating system."""

    def now(self) -> datetime:
        return datetime.now(UTC)
