"""Build Debian and AppImage packages from a frozen Linux flow bundle."""

from __future__ import annotations

import hashlib
import os
import platform
import shutil
import stat
import subprocess
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGING_DIR = Path(__file__).resolve().parent
DIST_DIR = ROOT / "dist"
BUILD_DIR = ROOT / "build"
ICON_PNG = PACKAGING_DIR / "icons" / "flow.png"
DESKTOP_FILE = PACKAGING_DIR / "linux" / "flow.desktop"
APPIMAGETOOL_VERSION = "1.9.1"
APPIMAGETOOL_RELEASES = {
    "x86_64": (
        "https://github.com/AppImage/appimagetool/releases/download/"
        f"{APPIMAGETOOL_VERSION}/appimagetool-x86_64.AppImage",
        "ed4ce84f0d9caff66f50bcca6ff6f35aae54ce8135408b3fa33abfc3cb384eb0",
    ),
    "aarch64": (
        "https://github.com/AppImage/appimagetool/releases/download/"
        f"{APPIMAGETOOL_VERSION}/appimagetool-aarch64.AppImage",
        "f0837e7448a0c1e4e650a93bb3e85802546e60654ef287576f46c71c126a9158",
    ),
}
DEB_DEPENDS = (
    "libc6",
    "libdbus-1-3",
    "libegl1",
    "libfontconfig1",
    "libgl1",
    "libglib2.0-0t64 | libglib2.0-0",
    "libx11-6",
    "libxcb1",
    "libxcb-cursor0",
    "libxcb-icccm4",
    "libxcb-image0",
    "libxcb-keysyms1",
    "libxcb-randr0",
    "libxcb-render-util0",
    "libxcb-shape0",
    "libxcb-xinerama0",
    "libxcb-xfixes0",
    "libxkbcommon0",
    "libxkbcommon-x11-0",
)


def linux_arch_label() -> str:
    """Return the flow artifact architecture label for this machine."""
    machine = platform.machine().lower()
    mapping = {"x86_64": "x86_64", "amd64": "x86_64", "aarch64": "arm64", "arm64": "arm64"}
    try:
        return mapping[machine]
    except KeyError as exc:
        raise RuntimeError(f"Unsupported Linux architecture: {platform.machine()}") from exc


def debian_architecture() -> str:
    """Return the Debian architecture name for this machine."""
    return {"x86_64": "amd64", "arm64": "arm64"}[linux_arch_label()]


def appimage_architecture() -> str:
    """Return the AppImage architecture name for this machine."""
    return {"x86_64": "x86_64", "arm64": "aarch64"}[linux_arch_label()]


def write_checksum(path: Path) -> Path:
    """Write a SHA-256 checksum file next to an artifact."""
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    checksum = path.with_suffix(path.suffix + ".sha256")
    checksum.write_text(f"{digest}  {path.name}\n", encoding="utf-8")
    return checksum


def sha256_file(path: Path) -> str:
    """Return the SHA-256 hex digest of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def make_executable(path: Path) -> None:
    """Mark a file as executable."""
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def desktop_entry(*, exec_path: str) -> str:
    """Return a desktop file with the given Exec path."""
    text = DESKTOP_FILE.read_text(encoding="utf-8")
    lines = []
    replaced = False
    for line in text.splitlines():
        if line.startswith("Exec="):
            lines.append(f"Exec={exec_path}")
            replaced = True
        else:
            lines.append(line)
    if not replaced:
        raise RuntimeError("Desktop file is missing an Exec entry")
    return "\n".join(lines) + "\n"


def launcher_script(target: str) -> str:
    """Return a POSIX launcher that starts the frozen binary."""
    return f'#!/bin/sh\nexec "{target}" "$@"\n'


def copy_icon(destination: Path) -> None:
    """Copy the application icon to a destination path."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ICON_PNG, destination)


def debian_control(version: str) -> str:
    """Return the Debian control file contents."""
    depends = ", ".join(DEB_DEPENDS)
    return (
        "Package: flow\n"
        f"Version: {version}\n"
        "Section: utils\n"
        "Priority: optional\n"
        f"Architecture: {debian_architecture()}\n"
        "Maintainer: hamid <geekmanesh@gmail.com>\n"
        f"Depends: {depends}\n"
        "Homepage: https://github.com/geekmanesh/flow\n"
        "Description: Offline-first personal budgeting desktop application\n"
        " flow helps you understand how much money you have, what you earn and spend,\n"
        " and which payments are coming due. All financial data stays on your device.\n"
    )


def stage_debian_tree(bundle: Path, staging: Path, version: str) -> None:
    """Populate a Debian package tree from a frozen bundle."""
    if staging.exists():
        shutil.rmtree(staging)
    opt_dir = staging / "opt" / "flow"
    shutil.copytree(bundle, opt_dir, symlinks=True)

    bin_dir = staging / "usr" / "bin"
    bin_dir.mkdir(parents=True)
    launcher = bin_dir / "flow"
    launcher.write_text(launcher_script("/opt/flow/flow"), encoding="utf-8")
    make_executable(launcher)

    applications = staging / "usr" / "share" / "applications"
    applications.mkdir(parents=True)
    (applications / "flow.desktop").write_text(
        desktop_entry(exec_path="/usr/bin/flow"),
        encoding="utf-8",
    )
    copy_icon(staging / "usr" / "share" / "icons" / "hicolor" / "256x256" / "apps" / "flow.png")

    doc_dir = staging / "usr" / "share" / "doc" / "flow"
    doc_dir.mkdir(parents=True)
    license_file = ROOT / "LICENSE"
    if license_file.exists():
        shutil.copy2(license_file, doc_dir / "copyright")

    debian = staging / "DEBIAN"
    debian.mkdir()
    (debian / "control").write_text(debian_control(version), encoding="utf-8")


def build_deb(bundle: Path, version: str, dist_dir: Path = DIST_DIR) -> list[Path]:
    """Build a .deb package and its checksum."""
    if shutil.which("dpkg-deb") is None:
        raise RuntimeError("dpkg-deb is required to build Debian packages")

    dist_dir.mkdir(parents=True, exist_ok=True)
    artifact = dist_dir / f"flow-{version}-linux-{linux_arch_label()}.deb"
    with tempfile.TemporaryDirectory(prefix="flow-deb-") as tmp:
        staging = Path(tmp) / "pkg"
        stage_debian_tree(bundle, staging, version)
        subprocess.check_call(
            ["dpkg-deb", "--root-owner-group", "--build", str(staging), str(artifact)]
        )
    return [artifact, write_checksum(artifact)]


def stage_appdir(bundle: Path, appdir: Path) -> None:
    """Populate an AppDir from a frozen bundle."""
    if appdir.exists():
        shutil.rmtree(appdir)
    lib_dir = appdir / "usr" / "lib" / "flow"
    shutil.copytree(bundle, lib_dir, symlinks=True)

    bin_dir = appdir / "usr" / "bin"
    bin_dir.mkdir(parents=True)
    launcher = bin_dir / "flow"
    launcher.write_text(
        '#!/bin/sh\nHERE=$(dirname "$(readlink -f "$0")")\nexec "$HERE/../lib/flow/flow" "$@"\n',
        encoding="utf-8",
    )
    make_executable(launcher)

    app_run = appdir / "AppRun"
    app_run.write_text(
        '#!/bin/sh\nHERE=$(dirname "$(readlink -f "$0")")\nexec "$HERE/usr/lib/flow/flow" "$@"\n',
        encoding="utf-8",
    )
    make_executable(app_run)

    (appdir / "flow.desktop").write_text(desktop_entry(exec_path="flow"), encoding="utf-8")
    copy_icon(appdir / "flow.png")
    copy_icon(appdir / ".DirIcon")
    applications = appdir / "usr" / "share" / "applications"
    applications.mkdir(parents=True)
    shutil.copy2(appdir / "flow.desktop", applications / "flow.desktop")
    copy_icon(appdir / "usr" / "share" / "icons" / "hicolor" / "256x256" / "apps" / "flow.png")


def download_appimagetool(destination: Path) -> Path:
    """Download and verify the pinned appimagetool AppImage."""
    arch = appimage_architecture()
    url, expected = APPIMAGETOOL_RELEASES[arch]
    destination.parent.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(url, destination)
    actual = sha256_file(destination)
    if actual != expected:
        destination.unlink(missing_ok=True)
        raise RuntimeError(
            f"appimagetool checksum mismatch for {arch}: expected {expected}, got {actual}"
        )
    make_executable(destination)
    return destination


def resolve_appimagetool() -> Path:
    """Return a usable appimagetool path, downloading it when needed."""
    override = os.environ.get("FLOW_APPIMAGETOOL")
    if override:
        path = Path(override)
        if not path.exists():
            raise RuntimeError(f"FLOW_APPIMAGETOOL does not exist: {path}")
        return path

    cached = BUILD_DIR / "appimagetool" / f"appimagetool-{appimage_architecture()}.AppImage"
    if cached.exists() and sha256_file(cached) == APPIMAGETOOL_RELEASES[appimage_architecture()][1]:
        make_executable(cached)
        return cached
    return download_appimagetool(cached)


def build_appimage(bundle: Path, version: str, dist_dir: Path = DIST_DIR) -> list[Path]:
    """Build an AppImage and its checksum."""
    dist_dir.mkdir(parents=True, exist_ok=True)
    artifact = dist_dir / f"flow-{version}-linux-{linux_arch_label()}.AppImage"
    tool = resolve_appimagetool()
    with tempfile.TemporaryDirectory(prefix="flow-appimage-") as tmp:
        appdir = Path(tmp) / "flow.AppDir"
        stage_appdir(bundle, appdir)
        env = os.environ.copy()
        env["ARCH"] = appimage_architecture()
        env["APPIMAGE_EXTRACT_AND_RUN"] = "1"
        subprocess.check_call(
            [str(tool), str(appdir), str(artifact)],
            env=env,
        )
    make_executable(artifact)
    return [artifact, write_checksum(artifact)]


def extract_deb(package: Path, destination: Path) -> Path:
    """Extract a .deb into a directory and return the frozen binary path."""
    destination.mkdir(parents=True, exist_ok=True)
    subprocess.check_call(["dpkg-deb", "-x", str(package), str(destination)])
    binary = destination / "opt" / "flow" / "flow"
    if not binary.exists():
        raise RuntimeError(f"Debian package is missing {binary}")
    return binary


def extract_appimage(package: Path, destination: Path) -> Path:
    """Extract an AppImage into a directory and return the frozen binary path."""
    destination.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["APPIMAGE_EXTRACT_AND_RUN"] = "1"
    subprocess.check_call(
        [str(package), "--appimage-extract"],
        cwd=destination,
        env=env,
        stdout=subprocess.DEVNULL,
    )
    binary = destination / "squashfs-root" / "usr" / "lib" / "flow" / "flow"
    if not binary.exists():
        raise RuntimeError(f"AppImage is missing {binary}")
    return binary


def smoke_binary(binary: Path) -> None:
    """Launch a packaged binary briefly and fail if it exits immediately."""
    from build_desktop import smoke_test

    smoke_test(binary.parent)


def build_linux_packages(bundle: Path, version: str, dist_dir: Path = DIST_DIR) -> list[Path]:
    """Build Linux .deb and AppImage artifacts from a frozen bundle."""
    if platform.system() != "Linux":
        raise RuntimeError("Linux packages can only be built on Linux")
    if not (bundle / "flow").exists():
        raise RuntimeError(f"Frozen Linux bundle is missing: {bundle / 'flow'}")

    artifacts = []
    artifacts.extend(build_deb(bundle, version, dist_dir))
    artifacts.extend(build_appimage(bundle, version, dist_dir))

    with tempfile.TemporaryDirectory(prefix="flow-pkg-smoke-") as tmp:
        tmp_path = Path(tmp)
        smoke_binary(extract_deb(artifacts[0], tmp_path / "deb"))
        smoke_binary(extract_appimage(artifacts[2], tmp_path / "appimage"))
    return artifacts


def main() -> None:
    """Build Linux packages from an existing frozen bundle in dist/flow."""
    from build_desktop import project_version

    version = os.environ.get("FLOW_VERSION", project_version())
    bundle = DIST_DIR / "flow"
    artifacts = build_linux_packages(bundle, version)
    for artifact in artifacts:
        print(artifact.relative_to(ROOT))


if __name__ == "__main__":
    main()
