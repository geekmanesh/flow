# Money and currency

flow never uses `float` for money.

## Representation

A `Money` value is an integer `amount_minor` plus a `Currency`. One US dollar is `100` minor units. One yen is `1` minor unit.

Currencies known to the application use ISO 4217 codes and exponents. A user may introduce another three-letter code only with an explicit precision.

## Rules

- Arithmetic is allowed only between matching currencies.
- Mixed-currency totals are not converted automatically.
- Construction from major units accepts `Decimal`, `str`, or `int`.
- Extra fractional digits are rejected unless rounding is requested.
- The default explicit rounding mode is half-up.

## Persistence

SQLite will store `amount_minor` and `currency` as separate columns. Cached account balances, when introduced, use the same representation.
