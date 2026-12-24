# ADR 0001: Modular monolith

## Status

Accepted

## Context

flow is a single-user desktop application. It needs clear domain boundaries without the operational cost of distributed services.

## Decision

Build a modular monolith with domain-driven bounded contexts inside one process and one local database.

## Consequences

- Deployment stays a single Debian application.
- Transactions can span related financial operations atomically.
- Module boundaries must be enforced by architecture rules and tests, because process isolation will not do it.
