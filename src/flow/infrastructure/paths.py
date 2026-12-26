"""Operating-system directory helpers for local application files."""

from __future__ import annotations

import os
import sys
from pathlib import Path

APP_DIR_NAME = "flow"
DATABASE_FILE_NAME = "flow.db"


def _xdg_dir(env_name: str, default: Path) -> Path:
    override = os.environ.get(env_name)
    if override:
        return Path(override)
    return default


def _windows_dir(env_name: str, *fallback: str) -> Path:
    override = os.environ.get(env_name)
    if override:
        return Path(override)
    return Path.home().joinpath(*fallback)


def data_dir() -> Path:
    """Return the directory for persistent application data."""
    override = os.environ.get("FLOW_DATA_DIR")
    if override:
        return Path(override)
    if sys.platform == "win32":
        return _windows_dir("LOCALAPPDATA", "AppData", "Local") / APP_DIR_NAME
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / APP_DIR_NAME
    return _xdg_dir("XDG_DATA_HOME", Path.home() / ".local" / "share") / APP_DIR_NAME


def config_dir() -> Path:
    """Return the directory for user configuration."""
    override = os.environ.get("FLOW_CONFIG_DIR")
    if override:
        return Path(override)
    if sys.platform == "win32":
        return _windows_dir("APPDATA", "AppData", "Roaming") / APP_DIR_NAME
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / APP_DIR_NAME
    return _xdg_dir("XDG_CONFIG_HOME", Path.home() / ".config") / APP_DIR_NAME


def cache_dir() -> Path:
    """Return the directory for disposable cache files."""
    override = os.environ.get("FLOW_CACHE_DIR")
    if override:
        return Path(override)
    if sys.platform == "win32":
        return _windows_dir("LOCALAPPDATA", "AppData", "Local") / APP_DIR_NAME / "Cache"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Caches" / APP_DIR_NAME
    return _xdg_dir("XDG_CACHE_HOME", Path.home() / ".cache") / APP_DIR_NAME


def database_path() -> Path:
    """Return the SQLite database path."""
    return data_dir() / DATABASE_FILE_NAME


def ensure_directory(path: Path) -> Path:
    """Create a directory if it does not already exist."""
    path.mkdir(parents=True, exist_ok=True)
    return path
