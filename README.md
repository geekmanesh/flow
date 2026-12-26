# flow

Offline-first personal budgeting desktop application for Linux, Windows, and macOS.

flow helps you understand how much money you have, what you earn and spend, what you owe, what others owe you, and which payments are coming due. All financial data stays on your device.

## Status

The desktop app can manage accounts and the transaction ledger: create and edit accounts, post and void transactions, search and filter activity, and switch between dark, light, and system themes. Budgets, calendar, debts, and reports are not in the window yet.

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

flow stores data in the platform application directories:

- Linux: `~/.local/share/flow/`, `~/.config/flow/`, `~/.cache/flow/`
- Windows: `%LOCALAPPDATA%\flow\`, `%APPDATA%\flow\`
- macOS: `~/Library/Application Support/flow/`, `~/Library/Caches/flow/`

`FLOW_DATA_DIR`, `FLOW_CONFIG_DIR`, and `FLOW_CACHE_DIR` override those locations.

Local SQLite storage is not encrypted.

## Releases

GitHub Actions publishes desktop builds, including Linux `.deb` and `.AppImage` packages, when a `v*` tag is pushed. See `docs/development/release.md`.

## License

MIT
