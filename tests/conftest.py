"""Shared pytest configuration."""

from __future__ import annotations

import os

# Headless Qt for automated tests. The desktop application itself uses the
# native platform plugin when launched by a user.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
