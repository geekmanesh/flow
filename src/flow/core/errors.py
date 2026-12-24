"""Error hierarchy for flow.

User-facing layers translate these errors into readable messages.
Technical details belong in local logs, never in ordinary dialogs.
"""

from __future__ import annotations


class FlowError(Exception):
    """Base error for expected application failures."""


class DomainError(FlowError):
    """A business rule or invariant was violated."""


class ValidationError(DomainError):
    """Input failed domain or application validation."""


class InvariantViolation(DomainError):
    """An aggregate or value object entered an illegal state."""


class ApplicationError(FlowError):
    """A use case could not be completed."""


class NotFoundError(ApplicationError):
    """A requested entity does not exist."""


class ConflictError(ApplicationError):
    """The operation conflicts with the current persisted state."""


class InfrastructureError(FlowError):
    """Persistence, filesystem, or operating-system integration failed."""


class DatabaseError(InfrastructureError):
    """A database operation failed."""
