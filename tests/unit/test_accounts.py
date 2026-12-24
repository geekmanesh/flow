from datetime import UTC, datetime

import pytest

from flow.core.errors import InvariantViolation, ValidationError
from flow.domain.accounts import Account, AccountType
from flow.domain.currency import Currency
from flow.domain.money import Money

USD = Currency.from_code("USD")
EUR = Currency.from_code("EUR")
CREATED = datetime(2026, 1, 15, 12, 0, tzinfo=UTC)


def test_open_account_sets_identity_and_opening_balance() -> None:
    account = Account.open(
        name="  Cash  ",
        account_type=AccountType.CASH,
        currency=USD,
        opening_balance=Money.from_major("25.00", USD),
        created_at=CREATED,
        description=" Wallet cash ",
    )
    assert account.name == "Cash"
    assert account.description == "Wallet cash"
    assert account.opening_balance.amount_minor == 2500
    assert account.archived is False


def test_opening_balance_must_match_account_currency() -> None:
    with pytest.raises(ValidationError, match="currency"):
        Account.open(
            name="Cash",
            account_type=AccountType.CASH,
            currency=USD,
            opening_balance=Money.from_major("10.00", EUR),
            created_at=CREATED,
        )


def test_empty_account_name_is_rejected() -> None:
    with pytest.raises(ValidationError, match="name"):
        Account.open(
            name="   ",
            account_type=AccountType.BANK,
            currency=USD,
            opening_balance=Money.zero(USD),
            created_at=CREATED,
        )


def test_archive_and_restore_account() -> None:
    account = Account.open(
        name="Bank",
        account_type=AccountType.BANK,
        currency=USD,
        opening_balance=Money.zero(USD),
        created_at=CREATED,
    )
    account.archive()
    assert account.archived is True
    with pytest.raises(InvariantViolation, match="already archived"):
        account.archive()
    with pytest.raises(InvariantViolation, match="cannot be edited"):
        account.rename("New name")
    account.restore()
    account.rename("Checking")
    assert account.name == "Checking"
