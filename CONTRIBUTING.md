# Contributing to flow

flow is an offline personal finance application. Correctness of money, balances, and history takes priority over visual polish.

GitHub (`geekmanesh/flow`) is the only remote repository. Use GitHub for clones, pull requests, CI, and releases. flow supports Linux only. A push to `main` publishes a release when Conventional Commits require a new version.

## Setup

```bash
uv sync
uv run pre-commit install
```

## Workflow

1. Create a focused branch from `develop`.
2. Implement one feature or fix.
3. Add or update tests.
4. Run quality checks.
5. Update documentation when behavior or architecture changes.
6. Open a pull request against `develop`.

## Quality checks

```bash
uv run ruff check src tests packaging
uv run ruff format --check src tests packaging
uv run mypy
uv run pytest
```

## Architecture rules

- Domain code must not import PySide6, SQLite, or infrastructure implementations.
- Application code coordinates use cases and depends on repository interfaces.
- Presentation code must not execute SQL or implement financial rules.
- Monetary amounts use integer minor units, never `float`.

## Commits

Use Conventional Commits, for example:

```text
feat(accounts): implement account management
fix(database): prevent duplicate transaction posting
docs: document application architecture
```

## Financial data

Never commit real databases, backups, receipts, or personal financial records.
