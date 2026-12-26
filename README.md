# flow

Offline-first personal budgeting desktop application for Linux.

flow helps you understand how much money you have, what you earn and spend, what you owe, what others owe you, and which payments are coming due. All financial data stays on your device.

## Status

The desktop app can manage accounts and the transaction ledger: create and edit accounts, post and void transactions, search and filter activity, switch between dark, light, and system themes, and scale the whole window. Budgets, calendar, debts, and reports are not in the window yet.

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

See `docs/architecture/overview.md` for the layering and bounded contexts.

## Data location

flow stores data in the Linux application directories:

- `~/.local/share/flow/`
- `~/.config/flow/`
- `~/.cache/flow/`

XDG variables override those defaults. `FLOW_DATA_DIR`, `FLOW_CONFIG_DIR`, and `FLOW_CACHE_DIR` override every location.

Local SQLite storage is not encrypted.

## Releases

A push to `main` runs GitHub Actions. When Conventional Commits require a new version, the workflow bumps the version, tags the release, and publishes Linux desktop builds, including `.deb` and `.AppImage` packages. See `docs/development/release.md`.

## License

MIT
