"""Tests for automatic release versioning."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

PACKAGING_DIR = Path(__file__).resolve().parents[2] / "packaging"
if str(PACKAGING_DIR) not in sys.path:
    sys.path.insert(0, str(PACKAGING_DIR))

import release  # noqa: E402


def test_feat_commit_requires_minor_bump() -> None:
    assert release.commit_bump_kind("feat(ci): publish Linux packages") == "minor"


def test_fix_commit_requires_patch_bump() -> None:
    assert release.commit_bump_kind("fix(database): keep ledger totals stable") == "patch"


def test_breaking_commit_requires_major_bump() -> None:
    assert release.commit_bump_kind("feat(api)!: drop legacy export") == "major"
    assert (
        release.commit_bump_kind(
            "fix(storage): rewrite schema\n\nBREAKING CHANGE: new database path"
        )
        == "major"
    )


def test_chore_and_release_commits_do_not_bump() -> None:
    assert release.commit_bump_kind("chore(ci): remove Windows jobs") is None
    assert release.commit_bump_kind("chore(release): v0.2.0 [skip ci]") is None
    assert release.commit_bump_kind("docs: describe Linux releases") is None


def test_strongest_bump_prefers_minor_over_patch() -> None:
    messages = [
        "fix(ui): keep the sidebar collapsed",
        "feat(ci): release from main",
        "chore(release): v0.1.0 [skip ci]",
    ]
    assert release.strongest_bump(messages) == "minor"


def test_bump_version_increments_semver() -> None:
    assert release.bump_version("0.1.0", "minor") == "0.2.0"
    assert release.bump_version("0.2.0", "patch") == "0.2.1"
    assert release.bump_version("0.2.1", "major") == "1.0.0"


def test_release_changelog_moves_unreleased_notes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text(
        "# Changelog\n\n"
        "## [Unreleased]\n\n"
        "<!-- version list -->\n\n"
        "### Added\n\n"
        "- Automatic Linux releases.\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(release, "CHANGELOG", changelog)

    release.release_changelog("0.2.0", released_on="2026-12-26")

    text = changelog.read_text(encoding="utf-8")
    assert "## [Unreleased]\n\n<!-- version list -->\n\n## [0.2.0] - 2026-12-26\n" in text
    assert "- Automatic Linux releases.\n" in text
    assert text.index("## [Unreleased]") < text.index("## [0.2.0] - 2026-12-26")
