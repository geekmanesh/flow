"""Currency model with explicit minor-unit precision."""

from __future__ import annotations

import re
from dataclasses import dataclass

from flow.core.errors import ValidationError

_CODE_PATTERN = re.compile(r"^[A-Z]{3}$")

# ISO 4217 minor-unit exponents for currencies flow knows by default.
# Unknown codes must be constructed with an explicit precision.
_REGISTRY: dict[str, tuple[int, str]] = {
    "AED": (2, "UAE dirham"),
    "EUR": (2, "Euro"),
    "GBP": (2, "Pound sterling"),
    "IRR": (2, "Iranian rial"),
    "JPY": (0, "Yen"),
    "KWD": (3, "Kuwaiti dinar"),
    "TRY": (2, "Turkish lira"),
    "USD": (2, "US dollar"),
}


@dataclass(frozen=True, slots=True)
class Currency:
    """A currency identified by code and minor-unit precision."""

    code: str
    minor_units: int
    name: str

    def __post_init__(self) -> None:
        if not _CODE_PATTERN.fullmatch(self.code):
            raise ValidationError("Currency code must be a three-letter ISO 4217 code.")
        if not isinstance(self.minor_units, int) or isinstance(self.minor_units, bool):
            raise ValidationError("Currency minor units must be an integer.")
        if self.minor_units < 0 or self.minor_units > 6:
            raise ValidationError("Currency minor units must be between 0 and 6.")
        if not self.name.strip():
            raise ValidationError("Currency name must not be empty.")

    @classmethod
    def from_code(cls, code: str) -> Currency:
        """Return a registered currency for an ISO 4217 code."""
        normalized = code.strip().upper()
        try:
            minor_units, name = _REGISTRY[normalized]
        except KeyError as exc:
            raise ValidationError(
                f"Currency {normalized!r} is not registered. "
                "Construct it with an explicit precision."
            ) from exc
        return cls(code=normalized, minor_units=minor_units, name=name)

    @property
    def scale(self) -> int:
        """Return 10 ** minor_units, the number of minor units in one major unit."""
        return int(pow(10, self.minor_units))


def registered_currency_codes() -> tuple[str, ...]:
    """Return the built-in currency codes in sorted order."""
    return tuple(sorted(_REGISTRY))
