"""Domain errors specific to the financial model."""

from flow.core.errors import DomainError, ValidationError


class CurrencyMismatchError(DomainError):
    """Raised when an operation mixes incompatible currencies."""


class InvalidMoneyError(ValidationError):
    """Raised when a monetary amount cannot be constructed."""
