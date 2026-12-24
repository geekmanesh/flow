"""Migration value types."""

from __future__ import annotations

import sqlite3
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Migration:
    """A single versioned schema change."""

    version: int
    name: str
    apply: Callable[[sqlite3.Connection], None]
