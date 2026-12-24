"""Shared pytest configuration."""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

import pytest

# Headless Qt for automated tests. The desktop application itself uses the
# native platform plugin when launched by a user.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


@pytest.fixture(autouse=True)
def isolate_user_directories(
    tmp_path_factory: pytest.TempPathFactory,
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[Path]:
    """Keep tests away from the user's real XDG data directories."""
    data = tmp_path_factory.mktemp("flow-data")
    config = tmp_path_factory.mktemp("flow-config")
    cache = tmp_path_factory.mktemp("flow-cache")
    monkeypatch.setenv("FLOW_DATA_DIR", str(data))
    monkeypatch.setenv("FLOW_CONFIG_DIR", str(config))
    monkeypatch.setenv("FLOW_CACHE_DIR", str(cache))
    yield data
