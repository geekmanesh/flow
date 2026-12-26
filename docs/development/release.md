# Release and GitHub CI/CD

flow uses GitHub as its only remote repository. GitHub Actions runs Linux quality checks and tagged Linux releases, and PyInstaller builds the desktop packages.

## Pipeline

| Trigger | What runs |
| --- | --- |
| Push or pull request | Ruff, mypy, and pytest on Linux. |
| Tag `v*` | Quality checks, Python packages, frozen Linux desktop builds, plus `.deb` and `.AppImage` packages. Artifacts are attached to the GitHub release. |

## Versioning

Create a release by tagging the commit on `main`:

```bash
git tag v0.1.0
git push origin v0.1.0
```

The tag must match the version in `pyproject.toml` and `src/flow/__init__.py`. The first release is `v0.1.0`.

Commit messages follow Conventional Commits:

- `feat`: minor version
- `fix` and `perf`: patch version
- other types do not create a release by themselves

## Desktop artifacts

Tag workflows produce:

- `flow-<version>-linux-x86_64.tar.gz`
- `flow-<version>-linux-arm64.tar.gz`
- `flow-<version>-linux-x86_64.deb`
- `flow-<version>-linux-arm64.deb`
- `flow-<version>-linux-x86_64.AppImage`
- `flow-<version>-linux-arm64.AppImage`
- SHA-256 checksum files
- Python wheel and source distribution

Each desktop archive contains a frozen application. Extract it and launch `flow`.

Install a Debian package with:

```bash
sudo apt install ./flow-<version>-linux-x86_64.deb
```

Run an AppImage with:

```bash
chmod +x flow-<version>-linux-x86_64.AppImage
./flow-<version>-linux-x86_64.AppImage
```

Build a desktop bundle locally with:

```bash
uv sync --group release
uv run python packaging/build_desktop.py
```

That command writes the tar archive, `.deb`, and `.AppImage` packages. Debian packaging needs `dpkg-deb`. AppImage packaging downloads the pinned `appimagetool` 1.9.1 release.

## Data locations

| Location | Data | Configuration | Cache |
| --- | --- | --- | --- |
| Linux | `$XDG_DATA_HOME/flow` or `~/.local/share/flow` | `$XDG_CONFIG_HOME/flow` or `~/.config/flow` | `$XDG_CACHE_HOME/flow` or `~/.cache/flow` |

`FLOW_DATA_DIR`, `FLOW_CONFIG_DIR`, and `FLOW_CACHE_DIR` override those locations.
