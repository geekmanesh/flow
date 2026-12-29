# Changelog

All notable changes to flow will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

<!-- version list -->

## [0.4.0] - 2026-12-29
## [0.3.0] - 2026-12-26

### Added

- Bundled Nunito Sans as the desktop UI font, loaded from local files.
- Whole-app interface scaling with Ctrl++, Ctrl+Shift++, Ctrl+-, and Ctrl+0.

### Changed

- Split GitHub Actions into reusable workflows and shared composite actions.
- Keep `uv.lock` in sync when an automatic release bumps the project version.
- Increase the default desktop type size and make the shell scale and adapt to window width.
## [0.2.0] - 2026-12-26

### Added

- Automatic GitHub releases from Conventional Commits on `main`.
- Linux `.deb` and `.AppImage` packages for GitHub releases.
- GitHub Actions CI on Linux, plus tagged desktop releases.
- Project initialization with uv, Ruff, pytest, mypy, and pre-commit.
- Minimal PySide6 application window.
- GitHub CI, release workflow, and contribution templates.
- Initial architecture documentation and ADRs.
- Domain foundation: identity, errors, events, repository and unit-of-work ports.
- Money and currency value objects using integer minor units.
- Property-based tests for monetary arithmetic and currency safety.
- SQLite connection management, XDG paths, and integrity checks.
- Versioned schema migrations with pre-migration backups.
- SQLite unit of work and parameterized repository helper.
- Transactional integrity tests and database architecture documentation.
- Database initialization on application startup.
- Account domain model with archive and restore rules.
- Account persistence, migration, and create/update/archive use cases.
- Transaction domain with ledger-derived account balances.
- Transaction persistence and income, expense, deposit, and withdrawal use cases.
- Atomic account transfers that do not count as income or expense.
- Transaction edits, voids, history, and ledger audit records.
- Dark mode as the default desktop display theme.
- Desktop shell with overview, accounts, transactions, and settings.
- Persistent theme and default currency settings.
- Search, date filters, account and transaction details, and grouped money display.
- Collapsible sidebar, inline form validation, and confirmation toasts.

### Removed

- Windows and macOS tests, packaging, release jobs, and runtime paths. flow supports Linux only.
- GitLab CI, GitLab release scripts, and python-semantic-release GitLab configuration. GitHub is the only remote repository.
