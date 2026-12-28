"""Build a frozen flow desktop bundle for Linux."""

from __future__ import annotations

import hashlib
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import time
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST_DIR = ROOT / "dist"
BUILD_DIR = ROOT / "build"
ENTRYPOINT = ROOT / "src" / "flow" / "__main__.py"
SMOKE_TIMEOUT_SECONDS = 8


def project_version() -> str:
    """Read the project version from pyproject.toml."""
    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    version = data.get("project", {}).get("version")
    if not isinstance(version, str) or not version:
        raise RuntimeError("project.version is missing from pyproject.toml")
    return version


def platform_labels() -> tuple[str, str]:
    """Return normalized OS and architecture labels for artifact names."""
    system = platform.system().lower()
    if system != "linux":
        raise RuntimeError(f"flow desktop builds support Linux only, not {platform.system()}")
    machine = platform.machine().lower()
    arch = {
        "x86_64": "x86_64",
        "amd64": "x86_64",
        "aarch64": "arm64",
        "arm64": "arm64",
    }.get(machine, machine)
    return "linux", arch


def pyinstaller_command() -> list[str]:
    """Return the PyInstaller command for a windowed onedir build."""
    return [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--windowed",
        "--onedir",
        "--name",
        "flow",
        "--collect-binaries",
        "shiboken6",
        "--collect-data",
        "flow",
        "--hidden-import",
        "PySide6.QtCore",
        "--hidden-import",
        "PySide6.QtGui",
        "--hidden-import",
        "PySide6.QtWidgets",
        "--hidden-import",
        "PySide6.QtSvg",
        "--exclude-module",
        "PySide6.QtQml",
        "--exclude-module",
        "PySide6.QtQuick",
        "--exclude-module",
        "PySide6.QtWebEngineCore",
        "--exclude-module",
        "PySide6.QtWebEngineWidgets",
        "--hidden-import",
        "flow",
        "--hidden-import",
        "flow.infrastructure.database.migrations.versions.v001_initial",
        "--hidden-import",
        "flow.infrastructure.database.migrations.versions.v002_accounts",
        "--hidden-import",
        "flow.infrastructure.database.migrations.versions.v003_transactions",
        "--distpath",
        str(DIST_DIR),
        "--workpath",
        str(BUILD_DIR / "pyinstaller"),
        "--specpath",
        str(BUILD_DIR),
        str(ENTRYPOINT),
    ]


def bundle_path() -> Path:
    """Return the frozen application produced by PyInstaller."""
    return DIST_DIR / "flow"


def executable_path(bundle: Path) -> Path:
    """Return the launchable binary inside a frozen bundle."""
    return bundle / "flow"


def smoke_test(bundle: Path) -> None:
    """Launch the frozen app briefly and fail if it exits immediately."""
    binary = executable_path(bundle)
    if not binary.exists():
        raise RuntimeError(f"Frozen executable is missing: {binary}")

    env = os.environ.copy()
    env["QT_QPA_PLATFORM"] = "offscreen"
    smoke_root = BUILD_DIR / "smoke"
    if smoke_root.exists():
        shutil.rmtree(smoke_root)
    env["FLOW_DATA_DIR"] = str(smoke_root / "data")
    env["FLOW_CONFIG_DIR"] = str(smoke_root / "config")
    env["FLOW_CACHE_DIR"] = str(smoke_root / "cache")

    process = subprocess.Popen(
        [str(binary)],
        cwd=str(bundle if bundle.is_dir() else bundle.parent),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        deadline = time.monotonic() + SMOKE_TIMEOUT_SECONDS
        while time.monotonic() < deadline:
            code = process.poll()
            if code is not None:
                stdout, stderr = process.communicate()
                raise RuntimeError(
                    "Frozen application exited during smoke test "
                    f"with code {code}.\n{stdout.decode()}\n{stderr.decode()}"
                )
            time.sleep(0.2)
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)


def write_tar(source: Path, destination: Path) -> None:
    """Create a gzip-compressed tar archive of a directory."""
    with tarfile.open(destination, "w:gz") as archive:
        archive.add(source, arcname=source.name)


def write_checksum(path: Path) -> Path:
    """Write a SHA-256 checksum file next to an artifact."""
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    checksum = path.with_suffix(path.suffix + ".sha256")
    checksum.write_text(f"{digest}  {path.name}\n", encoding="utf-8")
    return checksum


def copy_metadata(staging: Path) -> None:
    """Copy license and readme files into a Linux bundle."""
    for name in ("LICENSE", "README.md"):
        source = ROOT / name
        if source.exists() and staging.is_dir():
            shutil.copy2(source, staging / name)


def archive_bundle(bundle: Path, version: str) -> list[Path]:
    """Archive the frozen bundle and return the created artifact paths."""
    _os_label, arch = platform_labels()
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    archive = DIST_DIR / f"flow-{version}-linux-{arch}.tar.gz"
    write_tar(bundle, archive)
    return [archive, write_checksum(archive)]


def main() -> None:
    """Build, smoke-test, and archive a Linux desktop release."""
    platform_labels()
    version = os.environ.get("FLOW_VERSION", project_version())
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    subprocess.check_call(pyinstaller_command(), cwd=ROOT)

    bundle = bundle_path()
    if not bundle.exists():
        raise RuntimeError(f"PyInstaller did not produce {bundle}")
    copy_metadata(bundle)
    smoke_test(bundle)
    artifacts = archive_bundle(bundle, version)
    from linux_packages import build_linux_packages

    artifacts.extend(build_linux_packages(bundle, version))
    for artifact in artifacts:
        print(artifact.relative_to(ROOT))


if __name__ == "__main__":
    main()
