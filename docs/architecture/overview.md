# Architecture overview

flow is a modular monolith. One desktop process owns the UI, application services, domain model, and local SQLite database.

## Layers

```text
presentation  ->  application  ->  domain
                     |              ^
                     v              |
               infrastructure ------+
```

- **Domain** contains entities, value objects, aggregates, domain services, and business rules. It does not import PySide6, SQLite, or concrete repositories.
- **Application** contains use cases, commands, queries, DTOs, and repository interfaces. It orchestrates domain behavior inside transactions.
- **Infrastructure** implements SQLite persistence, migrations, backup, logging, and operating-system integration.
- **Presentation** contains PySide6 windows, pages, dialogs, and view models. It calls application use cases and never executes SQL.

`flow.bootstrap` is the composition root. It constructs infrastructure adapters and injects them into application services and the UI.

## Bounded contexts

The initial contexts are:

| Context | Responsibility |
| --- | --- |
| Accounts | Financial accounts, opening balances, archive state |
| Transactions | Posted ledger entries, transfers, edits, deletions |
| Categories | Income and expense classification |
| Income | Expected and received income, including salary |
| Expenses | Spending records and recurring expenses |
| Savings | Savings accounts versus savings goals |
| Debts | Liabilities, receivables, installments, repayments |
| Contacts | Local people and organizations |
| Calendar | Planned financial events and recurrence |
| Budgets | Period limits and utilization |
| Reports | Historical summaries and exports |

Contexts communicate through application use cases and identifiers, not by reaching into another context's tables from the UI.

## Current implementation

The shared kernel provides entity identity, domain events, error types, a clock port, repository ports, and a unit-of-work port. Architecture boundary tests enforce the import rules. Persistence and account aggregates begin in later phases.

## Related documents

- [Dependency rules](dependency-rules.md)
- [Bounded contexts](bounded-contexts.md)
- [Financial design decisions](financial-decisions.md)
- [ADR index](../adr/README.md)
- [Database architecture](../database/architecture.md)
