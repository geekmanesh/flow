from decimal import Decimal

import pytest

from flow.domain.currency import Currency
from flow.domain.errors import CurrencyMismatchError, InvalidMoneyError
from flow.domain.money import DEFAULT_ROUNDING, Money

USD = Currency.from_code("USD")
EUR = Currency.from_code("EUR")
JPY = Currency.from_code("JPY")


def test_from_major_converts_to_minor_units() -> None:
    money = Money.from_major("12.34", USD)
    assert money.amount_minor == 1234
    assert money.to_major() == Decimal("12.34")
    assert money.format() == "12.34 USD"


def test_yen_from_major_has_no_fraction() -> None:
    money = Money.from_major(1500, JPY)
    assert money.amount_minor == 1500
    assert money.format() == "1500 JPY"


def test_addition_and_subtraction_stay_in_minor_units() -> None:
    left = Money.from_major("10.50", USD)
    right = Money.from_major("1.25", USD)
    assert (left + right).amount_minor == 1175
    assert (left - right).amount_minor == 925


def test_mixed_currencies_cannot_be_added() -> None:
    dollars = Money.from_major("10.00", USD)
    euros = Money.from_major("10.00", EUR)
    with pytest.raises(CurrencyMismatchError):
        _ = dollars + euros


def test_float_amounts_are_rejected() -> None:
    with pytest.raises(InvalidMoneyError, match="floating-point"):
        Money.from_major(12.34, USD)  # type: ignore[arg-type]


def test_boolean_minor_units_are_rejected() -> None:
    with pytest.raises(InvalidMoneyError):
        Money.from_minor(True, USD)  # type: ignore[arg-type]


def test_extra_precision_requires_explicit_rounding() -> None:
    with pytest.raises(InvalidMoneyError, match="fractional digits"):
        Money.from_major("1.234", USD)

    rounded = Money.from_major("1.235", USD, rounding=DEFAULT_ROUNDING)
    assert rounded.amount_minor == 124


def test_integer_multiplication() -> None:
    money = Money.from_major("2.50", USD)
    assert (money * 3).amount_minor == 750
    assert (3 * money).amount_minor == 750


def test_comparisons_require_same_currency() -> None:
    smaller = Money.from_minor(100, USD)
    larger = Money.from_minor(200, USD)
    assert smaller < larger
    with pytest.raises(CurrencyMismatchError):
        _ = smaller < Money.from_minor(100, EUR)


def test_sign_helpers() -> None:
    assert Money.zero(USD).is_zero
    assert Money.from_minor(1, USD).is_positive
    assert Money.from_minor(-1, USD).is_negative
    assert abs(Money.from_minor(-250, USD)).amount_minor == 250


@pytest.mark.parametrize("amount", ["1e30", "-1e30", "1e999999999", "99999999999999999999"])
def test_amounts_beyond_storage_range_are_rejected(amount: str) -> None:
    with pytest.raises(InvalidMoneyError, match="too large"):
        Money.from_major(amount, Currency.from_code("USD"))


def test_largest_storable_amount_is_accepted() -> None:
    dollars = Currency.from_code("USD")
    assert Money.from_major("92233720368547758.07", dollars).amount_minor == 2**63 - 1
    with pytest.raises(InvalidMoneyError, match="too large"):
        Money.from_major("92233720368547758.08", dollars)
