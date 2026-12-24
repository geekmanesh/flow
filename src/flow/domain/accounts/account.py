"""Account aggregate."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from flow.core.errors import InvariantViolation, ValidationError
from flow.core.identity import EntityId
from flow.domain.currency import Currency
from flow.domain.money import Money


class AccountType(StrEnum):
    """Supported account kinds."""

    CASH = "cash"
    BANK = "bank"
    SAVINGS = "savings"
    WALLET = "wallet"
    EMERGENCY_FUND = "emergency_fund"
    OTHER = "other"


def _require_name(name: str) -> str:
    cleaned = name.strip()
    if not cleaned:
        raise ValidationError("Account name must not be empty.")
    if len(cleaned) > 80:
        raise ValidationError("Account name must be 80 characters or fewer.")
    return cleaned


@dataclass(slots=True)
class Account:
    """A store of value in a single currency."""

    id: EntityId
    name: str
    account_type: AccountType
    currency: Currency
    opening_balance: Money
    description: str
    created_at: datetime
    archived: bool = False

    def __post_init__(self) -> None:
        self.name = _require_name(self.name)
        self.description = self.description.strip()
        if self.opening_balance.currency != self.currency:
            raise ValidationError("Opening balance currency must match the account currency.")
        if self.created_at.tzinfo is None:
            raise ValidationError("Account creation time must be timezone-aware.")

    @classmethod
    def open(
        cls,
        *,
        name: str,
        account_type: AccountType,
        currency: Currency,
        opening_balance: Money,
        created_at: datetime,
        description: str = "",
        account_id: EntityId | None = None,
    ) -> Account:
        return cls(
            id=account_id if account_id is not None else EntityId.new(),
            name=name,
            account_type=account_type,
            currency=currency,
            opening_balance=opening_balance,
            description=description,
            created_at=created_at,
        )

    def rename(self, name: str) -> None:
        self._ensure_active()
        self.name = _require_name(name)

    def update_description(self, description: str) -> None:
        self._ensure_active()
        self.description = description.strip()

    def archive(self) -> None:
        if self.archived:
            raise InvariantViolation("Account is already archived.")
        self.archived = True

    def restore(self) -> None:
        if not self.archived:
            raise InvariantViolation("Account is not archived.")
        self.archived = False

    def _ensure_active(self) -> None:
        if self.archived:
            raise InvariantViolation("Archived accounts cannot be edited.")
