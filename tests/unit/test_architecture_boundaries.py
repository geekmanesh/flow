"""Enforce Clean Architecture import boundaries."""

from __future__ import annotations

import ast
from pathlib import Path

SRC_ROOT = Path(__file__).resolve().parents[2] / "src" / "flow"

DOMAIN_FORBIDDEN = (
    "PySide6",
    "sqlite3",
    "flow.infrastructure",
    "flow.presentation",
    "flow.application",
)
CORE_FORBIDDEN = (
    "PySide6",
    "sqlite3",
    "flow.infrastructure",
    "flow.presentation",
    "flow.application",
    "flow.domain",
)
APPLICATION_FORBIDDEN = (
    "PySide6",
    "sqlite3",
    "flow.infrastructure",
    "flow.presentation",
)
PRESENTATION_FORBIDDEN = (
    "sqlite3",
    "flow.infrastructure",
)


def _imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module is not None:
            modules.add(node.module)
    return modules


def _violations(package: str, forbidden: tuple[str, ...]) -> list[str]:
    package_root = SRC_ROOT / package
    if not package_root.exists():
        return []

    found: list[str] = []
    for path in sorted(package_root.rglob("*.py")):
        for module in _imported_modules(path):
            if any(module == item or module.startswith(f"{item}.") for item in forbidden):
                relative = path.relative_to(SRC_ROOT.parent)
                found.append(f"{relative} imports {module}")
    return found


def test_domain_does_not_import_outer_layers() -> None:
    assert _violations("domain", DOMAIN_FORBIDDEN) == []


def test_core_does_not_import_outer_layers() -> None:
    assert _violations("core", CORE_FORBIDDEN) == []


def test_application_does_not_import_infrastructure_or_ui() -> None:
    assert _violations("application", APPLICATION_FORBIDDEN) == []


def test_presentation_does_not_import_sqlite_or_infrastructure() -> None:
    assert _violations("presentation", PRESENTATION_FORBIDDEN) == []
