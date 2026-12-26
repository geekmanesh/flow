"""flow — offline-first personal budgeting desktop application."""

__version__ = "0.2.0"


def main() -> None:
    """Launch the flow desktop application."""
    from flow.main import main as run

    run()
