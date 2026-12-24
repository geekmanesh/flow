# Domain foundation

## Identity

Every aggregate uses `EntityId`, a frozen UUID value object. Identities are created in the domain or application layer and stored as strings in SQLite later.

## Errors

Expected failures use the `FlowError` hierarchy:

- `DomainError` and `ValidationError` for business rules
- `ApplicationError`, `NotFoundError`, and `ConflictError` for use cases
- `InfrastructureError` and `DatabaseError` for persistence

Presentation code translates these into readable messages. Raw database exceptions stay in local logs.

## Events

A `DomainEvent` records that something already happened. Events carry an identity, a timezone-aware timestamp, and the aggregate identity. Aggregates collect events in an `EventRecorder` until the use case commits.

## Ports

Application and domain code depend on `Repository` and `UnitOfWork` protocols. SQLite implementations arrive in Phase 2. Bootstrap remains the composition root and will inject those adapters.

## Time

`Clock` supplies timezone-aware UTC timestamps so tests can freeze time without patching the operating system.
