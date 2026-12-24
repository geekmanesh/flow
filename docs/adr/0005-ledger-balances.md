# ADR 0005: Ledger-derived account balances

## Status

Accepted

## Context

If balances are updated independently of transactions, edits, deletions, and failed operations can silently corrupt a user's finances.

## Decision

Treat posted transactions as the ledger. An account's current balance is its opening balance plus the effects of posted transactions. Cached balances, if stored, must be reconcilable from the ledger.

## Consequences

- Transfers, edits, and deletions update balances through ledger effects.
- Tests must prove that transfers do not change total wealth and that edits reverse the previous effect.
- Historical reports read posted activity, including archived accounts.
