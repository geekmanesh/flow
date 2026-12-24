"""Settings persistence ports."""

from __future__ import annotations

from typing import Protocol

from flow.core.interfaces.unit_of_work import UnitOfWork


class SettingsRepository(Protocol):
    """Persistence port for application settings."""

    def get(self, key: str) -> str | None:
        """Return a setting value, or None when it is unset."""

    def set(self, key: str, value: str) -> None:
        """Persist a setting value."""


class SettingsUnitOfWork(UnitOfWork, Protocol):
    """Unit of work that exposes the settings repository."""

    @property
    def settings(self) -> SettingsRepository:
        """Settings repository bound to this unit of work."""


class SettingsUnitOfWorkFactory(Protocol):
    """Creates a fresh settings unit of work."""

    def __call__(self) -> SettingsUnitOfWork:
        """Return a new unit of work."""
