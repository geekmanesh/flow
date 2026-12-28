# Financial design decisions

These decisions are binding for later implementation. They exist to prevent incorrect accounting.

## 1. Account balances

An account balance is derived:

```text
current balance = opening balance + posted ledger effects
```

The database may cache the current balance for display speed, but the ledger remains the source of truth. A cached balance that disagrees with the ledger is a defect.

## 2. Transaction edits

Editing a posted transaction is a controlled correction:

1. Reverse the original balance effect.
2. Validate the replacement.
3. Apply the new effect.
4. Persist both the change and an audit record in one database transaction.

Silent overwrite of financial history is not allowed.

## 3. Transfers

A transfer is one business operation with two ledger sides: debit the source account and credit the destination account. Both sides commit or roll back together. Transfers are excluded from income and expense totals.

## 4. Debts

Creating a debt records an obligation or receivable. It becomes a cash transaction only when money actually moves, for example when borrowed cash is deposited or a repayment is paid from an account. Partial repayment reduces the remaining balance exactly once.

## 5. Planned events versus posted transactions

A calendar event is a plan with states: planned, due, completed, overdue, cancelled. Completing an event creates the posted transaction in the same database transaction and stores the resulting transaction identifier on the event. A second completion attempt is rejected.

## 6. Recurrence

Recurring items store a rule: frequency, interval, start, optional end, and month-end policy. Occurrences are generated for the visible horizon and a bounded planning window. The application does not insert unlimited future rows.

## 7. Month-end dates

If a monthly rule is scheduled on day 31, shorter months use the last valid day of that month. The original day-of-month is preserved on the rule so later 31-day months still occur on the 31st.

## 8. Savings goals

A savings goal is not an account. Progress is calculated from linked account balances or recorded contributions according to the goal's funding mode. Moving money into a savings account is a transfer, not new wealth.

## 9. Multiple currencies

Each account and money value has a currency code and minor-unit precision. Arithmetic between different currencies is rejected. Totals across currencies are shown separately unless the user supplies an explicit exchange rate. flow does not fetch market rates.

## 10. Migrations and backups

Schema changes are versioned and applied transactionally at startup. A backup is taken before migrations and before restore. Restore writes to a temporary database, validates it, then replaces the live database. A failed restore leaves the existing data untouched. Backups use SQLite's backup API.

## 11. Audit history

Important financial mutations record action, entity, previous state, new state, and timestamp. Transaction states include the description, notes, and tags, so text corrections stay traceable. Application logs must not contain balances, account numbers, or other sensitive financial details.

## 12. Rollback

Every use case that changes financial state runs in a unit of work. If any step fails, the entire operation rolls back. The UI reports a user-facing error; technical detail goes to the local log.
