from datetime import date
from decimal import Decimal

from flow.domain.currency import Currency
from flow.domain.money import Money
from flow.presentation.formatters import format_date, format_money


def test_display_money_uses_grouping() -> None:
    amount = Money.from_major(Decimal("1500000"), Currency.from_code("IRR"))
    assert format_money(amount) == "1,500,000.00 IRR"


def test_display_date_is_readable() -> None:
    assert format_date(date(2026, 3, 3)) == "03 Mar 2026"
