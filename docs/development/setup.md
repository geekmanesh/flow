# Development setup

## Requirements

- Linux with Python 3.12+
- [uv](https://docs.astral.sh/uv/)
- A graphical session for launching the desktop window

## Install

```bash
git clone git@github.com:geekmanesh/flow.git
cd flow
uv sync
```

GitHub is the only remote repository for this project.

## Run

```bash
uv run flow
```

The desktop UI uses the bundled Nunito Sans font. Scale the whole window with `Ctrl++`, `Ctrl+Shift++`, `Ctrl+-`, and `Ctrl+0`. The scale is saved on this device.

## Test

```bash
uv run pytest
```

Qt tests use the offscreen platform plugin when `QT_QPA_PLATFORM=offscreen` is set. `tests/conftest.py` sets that default for automated runs.

## Quality

```bash
uv run ruff check src tests packaging
uv run ruff format src tests packaging
uv run mypy
```

Release packaging and the GitHub Actions layout are documented in `docs/development/release.md`.

## Branches

- `main`: stable
- `develop`: integration
- `feature/*`: features
- `fix/*`: bug fixes
