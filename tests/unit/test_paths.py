from pathlib import Path

import pytest

from flow.infrastructure.paths import cache_dir, config_dir, data_dir, database_path


def _clear_path_overrides(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in (
        "FLOW_DATA_DIR",
        "FLOW_CONFIG_DIR",
        "FLOW_CACHE_DIR",
        "XDG_DATA_HOME",
        "XDG_CONFIG_HOME",
        "XDG_CACHE_HOME",
    ):
        monkeypatch.delenv(name, raising=False)


def test_linux_paths_follow_xdg_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_path_overrides(monkeypatch)

    home = Path.home()
    assert data_dir() == home / ".local" / "share" / "flow"
    assert config_dir() == home / ".config" / "flow"
    assert cache_dir() == home / ".cache" / "flow"
    assert database_path() == home / ".local" / "share" / "flow" / "flow.db"


def test_linux_paths_honor_xdg_overrides(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_path_overrides(monkeypatch)
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "xdg-data"))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg-config"))
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "xdg-cache"))

    assert data_dir() == tmp_path / "xdg-data" / "flow"
    assert config_dir() == tmp_path / "xdg-config" / "flow"
    assert cache_dir() == tmp_path / "xdg-cache" / "flow"


def test_flow_overrides_win_over_xdg_defaults(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("FLOW_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("FLOW_CONFIG_DIR", str(tmp_path / "config"))
    monkeypatch.setenv("FLOW_CACHE_DIR", str(tmp_path / "cache"))

    assert data_dir() == tmp_path / "data"
    assert config_dir() == tmp_path / "config"
    assert cache_dir() == tmp_path / "cache"
