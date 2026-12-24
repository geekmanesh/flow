# flow

Offline-first personal budgeting desktop application for Debian Linux.

flow helps you understand how much money you have, what you earn and spend, what you owe, what others owe you, and which payments are coming due. All financial data stays on your device.

## Status

Phase 0 is complete: the project, tooling, CI, and a minimal desktop window are in place. The application is not yet ready for daily financial use.

## Features planned

- Accounts, transfers, and a transaction ledger
- Income, expenses, categories, and budgets
- Savings goals distinct from savings accounts
- Debts, receivables, and local contacts
- Financial calendar with scheduled and recurring events
- Dashboard, reports, and local CSV export
- Backup and restore of the local SQLite database

## Technology stack

- Python 3.12+
- uv
- PySide6 / Qt 6
- SQLite
- pytest, Ruff, mypy

## Development setup

```bash
uv sync
uv run flow
```

## Quality checks

```bash
uv run ruff check src tests
uv run ruff format --check src tests
uv run mypy
uv run pytest
```

## Project structure

```text
src/flow/           Application source
  bootstrap.py      Composition root
  presentation/     Qt windows and widgets
tests/              Automated tests
docs/               Architecture, ADRs, and development notes
```

Domain, application, and infrastructure packages will be added in later phases. See `docs/architecture/overview.md`.

## Data location

When persistence is implemented, flow will store data using XDG conventions:

- Data: `~/.local/share/flow/`
- Configuration: `~/.config/flow/`
- Cache: `~/.cache/flow/`

Local SQLite storage is not encrypted.

## License

MIT
