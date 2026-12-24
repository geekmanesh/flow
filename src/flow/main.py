"""Process entry point for the flow desktop application."""

from __future__ import annotations

from flow.bootstrap import run


def main() -> None:
    """Start the Qt event loop."""
    raise SystemExit(run())
