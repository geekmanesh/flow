"""Money value object stored as integer minor units."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Self

from flow.domain.currency import Currency
from flow.domain.errors import CurrencyMismatchError, InvalidMoneyError

_INTEGER_TYPES = (int,)

# Amounts are stored as signed 64-bit integers.
_MAX_ENTERED_MINOR = 2**63 - 1
_MAX_ENTERED_DIGITS = len(str(_MAX_ENTERED_MINOR))


def _require_int(value: object, *, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, _INTEGER_TYPES):
        raise InvalidMoneyError(f"{label} must be an integer minor-unit amount.")
    return value


def _to_decimal(value: Decimal | str | int) -> Decimal:
    if isinstance(value, (bool, float)):
        raise InvalidMoneyError("Monetary amounts must not use floating-point values.")
    if isinstance(value, Decimal):
        amount = value
    elif isinstance(value, int):
        amount = Decimal(value)
    elif isinstance(value, str):
        try:
            amount = Decimal(value)
        except InvalidOperation as exc:
            raise InvalidMoneyError("Monetary amount is not a valid decimal.") from exc
    else:
        raise InvalidMoneyError("Monetary amounts must not use floating-point values.")

    if not amount.is_finite():
        raise InvalidMoneyError("Monetary amount must be a finite decimal.")
    return amount


@dataclass(frozen=True, slots=True)
class Money:
    """An immutable monetary amount in one currency."""

    amount_minor: int
    currency: Currency

    def __post_init__(self) -> None:
        _require_int(self.amount_minor, label="Money amount")
        if not isinstance(self.currency, Currency):
            raise InvalidMoneyError("Money requires a Currency.")

    @classmethod
    def zero(cls, currency: Currency) -> Self:
        return cls(0, currency)

    @classmethod
    def from_minor(cls, amount_minor: int, currency: Currency) -> Self:
        return cls(amount_minor, currency)

    @classmethod
    def from_major(
        cls,
        amount: Decimal | str | int,
        currency: Currency,
        *,
        rounding: str | None = None,
    ) -> Self:
        """Create money from a major-unit amount such as ``12.34``.

        Extra fractional digits are rejected unless ``rounding`` is supplied.
        Floating-point values are never accepted.
        """
        decimal_amount = _to_decimal(amount)
        # Check the magnitude first: quantize() fails on values beyond the decimal context.
        whole_digits = decimal_amount.adjusted() + 1 + currency.minor_units
        if not decimal_amount.is_zero() and whole_digits > _MAX_ENTERED_DIGITS:
            raise InvalidMoneyError("Monetary amount is too large.")
        quantizer = Decimal(1).scaleb(-currency.minor_units)
        if rounding is None:
            quantized = decimal_amount.quantize(quantizer)
            if quantized != decimal_amount:
                raise InvalidMoneyError(
                    "Amount has more fractional digits than the currency allows."
                )
        else:
            quantized = decimal_amount.quantize(quantizer, rounding=rounding)

        minor = int(quantized.scaleb(currency.minor_units))
        if abs(minor) > _MAX_ENTERED_MINOR:
            raise InvalidMoneyError("Monetary amount is too large.")
        return cls(minor, currency)

    def _ensure_same_currency(self, other: Money) -> None:
        if self.currency != other.currency:
            raise CurrencyMismatchError(
                f"Cannot operate on {self.currency.code} and {other.currency.code}."
            )

    def __add__(self, other: Money) -> Money:
        self._ensure_same_currency(other)
        return Money(self.amount_minor + other.amount_minor, self.currency)

    def __sub__(self, other: Money) -> Money:
        self._ensure_same_currency(other)
        return Money(self.amount_minor - other.amount_minor, self.currency)

    def __neg__(self) -> Money:
        return Money(-self.amount_minor, self.currency)

    def __abs__(self) -> Money:
        return Money(abs(self.amount_minor), self.currency)

    def __mul__(self, factor: int) -> Money:
        multiplier = _require_int(factor, label="Money multiplier")
        return Money(self.amount_minor * multiplier, self.currency)

    def __rmul__(self, factor: int) -> Money:
        return self.__mul__(factor)

    def __lt__(self, other: Money) -> bool:
        self._ensure_same_currency(other)
        return self.amount_minor < other.amount_minor

    def __le__(self, other: Money) -> bool:
        self._ensure_same_currency(other)
        return self.amount_minor <= other.amount_minor

    def __gt__(self, other: Money) -> bool:
        self._ensure_same_currency(other)
        return self.amount_minor > other.amount_minor

    def __ge__(self, other: Money) -> bool:
        self._ensure_same_currency(other)
        return self.amount_minor >= other.amount_minor

    @property
    def is_zero(self) -> bool:
        return self.amount_minor == 0

    @property
    def is_positive(self) -> bool:
        return self.amount_minor > 0

    @property
    def is_negative(self) -> bool:
        return self.amount_minor < 0

    def to_major(self) -> Decimal:
        """Return the amount in major units as an exact Decimal."""
        return Decimal(self.amount_minor).scaleb(-self.currency.minor_units)

    def format(self) -> str:
        """Return a locale-independent representation such as ``12.34 USD``."""
        major = self.to_major()
        return f"{major:.{self.currency.minor_units}f} {self.currency.code}"


# Re-export the default rounding mode used when callers opt in to rounding.
DEFAULT_ROUNDING = ROUND_HALF_UP
