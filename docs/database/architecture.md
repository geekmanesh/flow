# Database architecture

flow stores financial data in a local SQLite database. On Linux the default location is `$XDG_DATA_HOME/flow/flow.db`, which falls back to `~/.local/share/flow/flow.db`. Windows uses `%LOCALAPPDATA%\flow\flow.db`. macOS uses `~/Library/Application Support/flow/flow.db`.

## Connection policy

Every connection:

- enables foreign keys
- sets a busy timeout of 5 seconds
- uses WAL mode for file databases
- uses explicit `BEGIN` / `COMMIT` / `ROLLBACK`
- returns rows as `sqlite3.Row`

Tests use temporary databases. They never open the user's real data file.

`FLOW_DATA_DIR`, `FLOW_CONFIG_DIR`, and `FLOW_CACHE_DIR` override the platform locations. Automated tests set those variables so they cannot touch a real user database.

## Migrations

Schema changes are versioned. On startup the application:

1. opens the database
2. reads `schema_migrations`
3. backs up an existing database when migrations are pending
4. applies each pending migration in its own transaction
5. runs `PRAGMA integrity_check` and `PRAGMA foreign_key_check`

A failed migration rolls back. A database newer than the application is rejected. flow never deletes or recreates an existing database to recover from a schema error.

## Unit of Work

Use cases that change persisted state run inside `SqliteUnitOfWork`. If the use case exits without committing, or raises, the transaction rolls back.

## Current schema

Version 1 creates:

- `schema_migrations`
- `app_settings`

Version 2 creates:

- `accounts`

Version 3 creates:

- `transactions`
- `transaction_tags`
- `ledger_audit`

Indexes are added with the tables they serve.

## Backups

Backups use SQLite's backup API rather than copying an open database file. Pre-migration backups are written under the data directory's `backups/` folder.

Local SQLite storage is not encrypted.
