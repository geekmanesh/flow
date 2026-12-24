# ADR 0004: Integer minor units for money

## Status

Accepted

## Context

Binary floating-point cannot represent many decimal currency amounts exactly. Financial totals must be reproducible.

## Decision

Represent money as integer minor units plus a currency code. Persist `amount_minor` and `currency` in SQLite. Perform arithmetic only on matching currencies. Apply rounding explicitly when converting from user input.

## Consequences

- `float` is forbidden for money.
- Currency precision is part of the currency model, for example 0 for IRR and 2 for USD or EUR.
- Display formatting is a presentation concern; storage remains integer minor units.
