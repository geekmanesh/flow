"""Registered schema migrations, in version order."""

from flow.infrastructure.database.migrations.types import Migration
from flow.infrastructure.database.migrations.versions import (
    v001_initial,
    v002_accounts,
    v003_transactions,
)

MIGRATIONS: tuple[Migration, ...] = (
    v001_initial.MIGRATION,
    v002_accounts.MIGRATION,
    v003_transactions.MIGRATION,
)
