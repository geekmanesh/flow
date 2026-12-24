# Dependency rules

These rules keep financial logic testable without Qt or a real user database.

## Allowed dependencies

| From | May depend on |
| --- | --- |
| Domain | Core types and the Python standard library |
| Application | Domain, core types, repository and unit-of-work interfaces |
| Infrastructure | Application interfaces, domain, SQLite, OS APIs |
| Presentation | Application use cases, DTOs, PySide6 |
| Bootstrap | All layers, for composition only |

## Forbidden dependencies

- Domain must not import `PySide6`, `sqlite3`, or `flow.infrastructure`.
- Domain must not import `flow.presentation`.
- Application must not import concrete infrastructure classes.
- Presentation must not import `sqlite3` or repository implementations.
- Presentation must not compute balances, budget utilization, or debt remaining amounts.

## Enforcement

`tests/unit/test_architecture_boundaries.py` fails if a layer imports a forbidden module. Reviews must still reject business logic that leaks into presentation even when imports remain legal.

## Why this matters

Account balances, transfers, debt repayments, and event completion must remain correct even if the UI is replaced. The domain is the source of those rules.
