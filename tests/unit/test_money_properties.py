from decimal import Decimal

import pytest
from hypothesis import given
from hypothesis import strategies as st

from flow.domain.currency import Currency, registered_currency_codes
from flow.domain.errors import CurrencyMismatchError, InvalidMoneyError
from flow.domain.money import Money

CURRENCIES = tuple(Currency.from_code(code) for code in registered_currency_codes())
MINORS = st.integers(min_value=-1_000_000_000_000, max_value=1_000_000_000_000)
CURRENCY = st.sampled_from(CURRENCIES)


@st.composite
def money_values(draw: st.DrawFn) -> Money:
    return Money.from_minor(draw(MINORS), draw(CURRENCY))


@st.composite
def same_currency_pair(draw: st.DrawFn) -> tuple[Money, Money]:
    currency = draw(CURRENCY)
    return (
        Money.from_minor(draw(MINORS), currency),
        Money.from_minor(draw(MINORS), currency),
    )


@given(money_values())
def test_amount_minor_is_always_int(money: Money) -> None:
    assert type(money.amount_minor) is int
    assert not isinstance(money.amount_minor, bool)


@given(same_currency_pair())
def test_addition_is_commutative(pair: tuple[Money, Money]) -> None:
    left, right = pair
    assert left + right == right + left


@given(same_currency_pair())
def test_subtraction_inverts_addition(pair: tuple[Money, Money]) -> None:
    left, right = pair
    assert (left + right) - right == left


@given(money_values())
def test_negation_cancels(money: Money) -> None:
    assert money + (-money) == Money.zero(money.currency)


@given(money_values())
def test_major_unit_round_trip(money: Money) -> None:
    restored = Money.from_major(money.to_major(), money.currency)
    assert restored == money
    assert isinstance(money.to_major(), Decimal)


@given(money_values(), st.integers(min_value=-20, max_value=20))
def test_integer_multiplication_matches_repeated_addition(
    money: Money,
    factor: int,
) -> None:
    total = Money.zero(money.currency)
    step = money if factor >= 0 else -money
    for _ in range(abs(factor)):
        total = total + step
    assert money * factor == total


@given(MINORS, MINORS)
def test_mixed_currency_addition_always_fails(left_minor: int, right_minor: int) -> None:
    dollars = Money.from_minor(left_minor, Currency.from_code("USD"))
    euros = Money.from_minor(right_minor, Currency.from_code("EUR"))
    with pytest.raises(CurrencyMismatchError):
        _ = dollars + euros


@given(st.floats(allow_nan=False, allow_infinity=False, width=32))
def test_float_construction_is_rejected(amount: float) -> None:
    with pytest.raises(InvalidMoneyError):
        Money.from_major(amount, Currency.from_code("USD"))  # type: ignore[arg-type]
