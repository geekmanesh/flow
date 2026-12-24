# ADR 0002: PySide6 for the desktop UI

## Status

Accepted

## Context

flow targets Debian Linux and needs a native desktop window, layouts, themes, and later charts and notifications.

## Decision

Use PySide6 with Qt 6. Depend on `pyside6-essentials` until charts or other add-on modules are required.

## Consequences

- The UI can follow native window behavior on Debian.
- Domain and application code must remain free of Qt imports.
- Qt tests run with the offscreen platform plugin in CI.
