# Release and GitLab CI/CD

flow uses GitLab CI for quality checks, [python-semantic-release](https://python-semantic-release.readthedocs.io/) for versioning, and PyInstaller for desktop builds.

## Pipeline

| Trigger | What runs |
| --- | --- |
| Branch or merge request | Ruff, mypy, and pytest on Linux. Pytest also runs on Windows and macOS when those runners are enabled. |
| Push to the default branch | Quality checks, then semantic-release. Conventional Commits decide the next version. |
| Tag `v*` | Python packages plus frozen desktop builds for Linux, Windows, and macOS. Artifacts are attached to the GitLab release. |

Linux jobs use shared Docker runners. Windows, macOS, and Linux arm64 jobs run automatically on GitLab.com. On a self-hosted GitLab, enable them with CI/CD variables after registering matching runners:

| Variable | Purpose |
| --- | --- |
| `FLOW_WINDOWS_CI=true` | Run Windows test and build jobs |
| `FLOW_MACOS_CI=true` | Run macOS test and build jobs |
| `FLOW_LINUX_ARM_CI=true` | Run Linux arm64 desktop builds |
| `WINDOWS_RUNNER_TAG` | Windows runner tag. Default: `saas-windows-medium-amd64` |
| `MACOS_RUNNER_TAG` | macOS runner tag. Default: `saas-macos-medium-m1` |
| `LINUX_ARM_RUNNER_TAG` | Linux arm64 runner tag. Default: `saas-linux-medium-arm64` |

Set a variable to `false` to disable that platform even on GitLab.com.

## GitLab project setup

1. Push this repository to GitLab and enable CI/CD.
2. Create a project access token or personal access token with `api`, `read_repository`, and `write_repository`.
3. Store the token as a masked, protected CI/CD variable named `GITLAB_TOKEN`.
4. Protect the default branch and `v*` tags.
5. Allow the release job to push the version commit and tag. If you use a project access token, give it Maintainer access.

semantic-release reads `GITLAB_TOKEN`. The publish job uses `CI_JOB_TOKEN` to upload packages.

## Versioning

Commit messages follow Conventional Commits:

- `feat`: minor version
- `fix` and `perf`: patch version
- other types do not create a release by themselves

On a successful release, semantic-release updates `pyproject.toml`, `src/flow/__init__.py`, and `CHANGELOG.md`, commits `chore(release): X.Y.Z`, tags `vX.Y.Z`, and creates the GitLab release.

The project starts at `0.1.0` and allows `0.x` versions. A breaking change while the major version is `0` bumps the minor version.

## Desktop artifacts

Tag pipelines produce:

- `flow-<version>-linux-x86_64.tar.gz`
- `flow-<version>-linux-arm64.tar.gz` when an arm64 runner is available
- `flow-<version>-windows-x86_64.zip`
- `flow-<version>-macos-arm64.zip`
- SHA-256 checksum files
- Python wheel and source distribution

Each desktop archive contains a frozen application. Extract it and launch `flow`, `flow.exe`, or `flow.app`.

Build a desktop bundle locally with:

```bash
uv sync --group release
uv run python packaging/build_desktop.py
```

## Data locations

| Platform | Data | Configuration | Cache |
| --- | --- | --- | --- |
| Linux | `$XDG_DATA_HOME/flow` or `~/.local/share/flow` | `$XDG_CONFIG_HOME/flow` or `~/.config/flow` | `$XDG_CACHE_HOME/flow` or `~/.cache/flow` |
| Windows | `%LOCALAPPDATA%\flow` | `%APPDATA%\flow` | `%LOCALAPPDATA%\flow\Cache` |
| macOS | `~/Library/Application Support/flow` | `~/Library/Application Support/flow` | `~/Library/Caches/flow` |

`FLOW_DATA_DIR`, `FLOW_CONFIG_DIR`, and `FLOW_CACHE_DIR` override those locations on every platform.
