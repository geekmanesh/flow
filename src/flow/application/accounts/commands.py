"""Account commands."""

from __future__ import annotations

from dataclasses import dataclass

from flow.domain.accounts import AccountType


@dataclass(frozen=True, slots=True)
class CreateAccountCommand:
    name: str
    account_type: AccountType
    currency_code: str
    opening_balance_major: str
    description: str = ""


@dataclass(frozen=True, slots=True)
class UpdateAccountCommand:
    account_id: str
    name: str
    description: str
