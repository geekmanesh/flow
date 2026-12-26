"""Tests for Linux Debian and AppImage packaging helpers."""

from __future__ import annotations

import shutil
import stat
import subprocess
import sys
from pathlib import Path

import pytest

PACKAGING_DIR = Path(__file__).resolve().parents[2] / "packaging"
if str(PACKAGING_DIR) not in sys.path:
    sys.path.insert(0, str(PACKAGING_DIR))

import linux_packages  # noqa: E402


def _fake_bundle(root: Path) -> Path:
    bundle = root / "flow"
    bundle.mkdir()
    binary = bundle / "flow"
    binary.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    binary.chmod(binary.stat().st_mode | stat.S_IXUSR)
    (bundle / "_internal").mkdir()
    (bundle / "LICENSE").write_text("MIT\n", encoding="utf-8")
    return bundle


def test_debian_architecture_matches_linux_label() -> None:
    label = linux_packages.linux_arch_label()
    expected = {"x86_64": "amd64", "arm64": "arm64"}[label]
    assert linux_packages.debian_architecture() == expected


def test_desktop_entry_rewrites_exec_path() -> None:
    text = linux_packages.desktop_entry(exec_path="/usr/bin/flow")
    assert "Exec=/usr/bin/flow\n" in text
    assert "Icon=flow\n" in text
    assert "Name=flow\n" in text


def test_stage_debian_tree_installs_launcher_and_desktop_file(tmp_path: Path) -> None:
    bundle = _fake_bundle(tmp_path)
    staging = tmp_path / "pkg"
    linux_packages.stage_debian_tree(bundle, staging, "0.1.0")

    control = (staging / "DEBIAN" / "control").read_text(encoding="utf-8")
    assert "Package: flow\n" in control
    assert "Version: 0.1.0\n" in control
    assert f"Architecture: {linux_packages.debian_architecture()}\n" in control
    assert (staging / "opt" / "flow" / "flow").exists()
    launcher = staging / "usr" / "bin" / "flow"
    assert launcher.read_text(encoding="utf-8") == '#!/bin/sh\nexec "/opt/flow/flow" "$@"\n'
    assert launcher.stat().st_mode & stat.S_IXUSR
    desktop = (staging / "usr" / "share" / "applications" / "flow.desktop").read_text(
        encoding="utf-8"
    )
    assert "Exec=/usr/bin/flow\n" in desktop
    icon = staging / "usr" / "share" / "icons" / "hicolor" / "256x256" / "apps" / "flow.png"
    assert icon.exists()


def test_stage_appdir_contains_apprun_and_icon(tmp_path: Path) -> None:
    bundle = _fake_bundle(tmp_path)
    appdir = tmp_path / "flow.AppDir"
    linux_packages.stage_appdir(bundle, appdir)

    app_run = appdir / "AppRun"
    assert app_run.exists()
    assert app_run.stat().st_mode & stat.S_IXUSR
    assert (appdir / "usr" / "lib" / "flow" / "flow").exists()
    assert (appdir / "flow.desktop").read_text(encoding="utf-8").startswith("[Desktop Entry]\n")
    assert (appdir / "flow.png").exists()
    assert (appdir / ".DirIcon").exists()


@pytest.mark.skipif(shutil.which("dpkg-deb") is None, reason="dpkg-deb is required")
def test_build_deb_creates_installable_archive(tmp_path: Path) -> None:
    bundle = _fake_bundle(tmp_path)
    artifacts = linux_packages.build_deb(bundle, "0.1.0", tmp_path / "dist")
    package, checksum = artifacts
    assert package.name == f"flow-0.1.0-linux-{linux_packages.linux_arch_label()}.deb"
    assert checksum.name == f"{package.name}.sha256"
    listing = subprocess.check_output(["dpkg-deb", "-c", str(package)], text=True)
    assert "./opt/flow/flow" in listing
    assert "./usr/bin/flow" in listing
    info = subprocess.check_output(["dpkg-deb", "-I", str(package)], text=True)
    assert "Package: flow" in info
    assert "Version: 0.1.0" in info
