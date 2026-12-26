# Release and GitHub CI/CD

flow uses GitHub as its only remote repository. GitHub Actions runs Linux quality checks and publishes Linux releases from `main`.

## Pipeline

| Trigger | What runs |
| --- | --- |
| Push or pull request | Ruff, mypy, and pytest on Linux. |
| Push to `main` | Quality checks, then an automatic release when Conventional Commits require a new version. |

A release needs no manual tag. After quality checks pass, the workflow:

1. Reads Conventional Commits since the latest `v*` tag.
2. Bumps `pyproject.toml`, `src/flow/__init__.py`, and `CHANGELOG.md`.
3. Commits the version change and pushes a matching `v*` tag.
4. Builds the Python packages and Linux desktop artifacts for x86_64 and arm64.
5. Publishes the GitHub release with those artifacts.

Commit messages follow Conventional Commits:

- `feat`: minor version
- `fix` and `perf`: patch version
- a breaking change: major version
- other types do not create a release by themselves

## Desktop artifacts

Release workflows produce:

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
