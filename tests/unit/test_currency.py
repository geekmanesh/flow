import pytest

from flow.core.errors import ValidationError
from flow.domain.currency import Currency, registered_currency_codes


def test_registered_usd_uses_two_minor_units() -> None:
    usd = Currency.from_code("usd")
    assert usd.code == "USD"
    assert usd.minor_units == 2
    assert usd.scale == 100


def test_yen_has_zero_minor_units() -> None:
    yen = Currency.from_code("JPY")
    assert yen.minor_units == 0
    assert yen.scale == 1


def test_unknown_currency_requires_explicit_precision() -> None:
    with pytest.raises(ValidationError, match="not registered"):
        Currency.from_code("XYZ")

    custom = Currency(code="XYZ", minor_units=2, name="Custom unit")
    assert custom.code == "XYZ"


def test_invalid_currency_code_is_rejected() -> None:
    with pytest.raises(ValidationError, match="three-letter"):
        Currency(code="US", minor_units=2, name="Broken")


def test_registry_includes_rial_and_euro() -> None:
    codes = registered_currency_codes()
    assert "IRR" in codes
    assert "EUR" in codes
