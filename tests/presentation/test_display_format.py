import time
from datetime import UTC, date, datetime
from decimal import Decimal

import pytest

from flow.domain.currency import Currency
from flow.domain.money import Money
from flow.presentation.formatters import (
    format_date,
    format_datetime,
    format_money,
    parse_amount_text,
)


def test_display_money_uses_grouping() -> None:
    amount = Money.from_major(Decimal("1500000"), Currency.from_code("IRR"))
    assert format_money(amount) == "1,500,000.00 IRR"


def test_display_date_is_readable() -> None:
    assert format_date(date(2026, 3, 3)) == "03 Mar 2026"


def test_display_time_is_local(monkeypatch: pytest.MonkeyPatch) -> None:
    try:
        with monkeypatch.context() as patch:
            patch.setenv("TZ", "XYZ-3:30")
            time.tzset()
            instant = datetime(2026, 3, 3, 22, 0, tzinfo=UTC)
            assert format_datetime(instant) == "04 Mar 2026, 01:30"
    finally:
        time.tzset()


@pytest.mark.parametrize(
    ("typed", "parsed"),
    [
        (" 1,500.00 ", "1500.00"),
        ("-1,234,567", "-1234567"),
        ("12.50", "12.50"),
        ("12,50", "12,50"),
        ("1,50,000", "1,50,000"),
    ],
)
def test_typed_amount_accepts_only_display_grouping(typed: str, parsed: str) -> None:
    assert parse_amount_text(typed) == parsed
