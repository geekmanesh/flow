# ADR 0003: SQLite for local persistence

## Status

Accepted

## Context

The product must work completely offline. The user owns the data. A server database would add operational and privacy cost without benefit for a personal desktop ledger.

## Decision

Store application data in SQLite using the Python `sqlite3` module. Enable foreign keys, WAL mode, busy timeout, migrations, and the SQLite backup API.

## Consequences

- The database is a local file under the platform application data directory. Linux uses XDG locations.
- Concurrent writers are limited; the desktop process is the primary writer.
- Local SQLite storage is not encrypted. The product must not claim otherwise.
