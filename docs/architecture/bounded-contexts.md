# Bounded contexts

Each context owns its language, invariants, and persistence mapping. Shared concepts such as `Money` and entity identifiers live in the core domain kernel.

## Accounts

An account is a store of value: cash, bank, wallet, savings account, or a custom type. Each account has one currency. Archived accounts remain visible in history.

## Transactions

A posted transaction is an immutable-enough ledger fact. Corrections are recorded by reversing the previous balance effect and applying the new one, or by an explicit reversing entry. Transfers move value between accounts and are neither income nor expense.

## Income and expenses

Income and expenses classify posted activity and expected activity. Expected salary is a calendar event until the user records receipt. Receipt creates one posted transaction.

## Savings

A savings account is an asset. A savings goal is an intention with a target amount and optional date. Goal progress is derived from linked funds and contributions. The same money is never counted twice.

## Debts and contacts

A debt records an obligation or receivable with a remaining balance. Creating a debt does not automatically become income or expense. Cash movement is recorded only when money actually changes hands. Contacts are local and never synchronized.

## Calendar

A scheduled event is a plan. Completing it posts the corresponding transaction atomically and cannot post twice. Recurrence is stored as a rule; occurrences are generated for a planning horizon rather than written infinitely into the database.

## Budgets and reports

Budgets measure posted spending in a period against a limit. Reports read historical posted activity, including archived accounts, and never invent totals.
