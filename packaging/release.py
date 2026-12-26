"""Compute and apply the next automatic GitHub release version."""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import tomllib
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYPROJECT = ROOT / "pyproject.toml"
INIT_FILE = ROOT / "src" / "flow" / "__init__.py"
CHANGELOG = ROOT / "CHANGELOG.md"
VERSION_LIST_FLAG = "<!-- version list -->"
RELEASE_FILES = ("pyproject.toml", "src/flow/__init__.py", "CHANGELOG.md", "uv.lock")
GIT_AUTHOR_NAME = "github-actions[bot]"
GIT_AUTHOR_EMAIL = "41898282+github-actions[bot]@users.noreply.github.com"
CONVENTIONAL_COMMIT = re.compile(
    r"^(?P<type>feat|fix|perf|chore|docs|style|refactor|test|ci|build|revert)"
    r"(?:\((?P<scope>[^)]+)\))?"
    r"(?P<breaking>!)?"
    r":\s+"
)
VERSION_PATTERN = re.compile(
    r"^(?P<major>0|[1-9]\d*)\.(?P<minor>0|[1-9]\d*)\.(?P<patch>0|[1-9]\d*)$"
)
RELEASE_SUBJECT = re.compile(r"^chore\(release\): v?\d+\.\d+\.\d+")


def project_version() -> str:
    """Read the project version from pyproject.toml."""
    data = tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))
    version = data.get("project", {}).get("version")
    if not isinstance(version, str) or not VERSION_PATTERN.fullmatch(version):
        raise RuntimeError("project.version must be a MAJOR.MINOR.PATCH string")
    return version


def parse_version(version: str) -> tuple[int, int, int]:
    """Parse a MAJOR.MINOR.PATCH version string."""
    match = VERSION_PATTERN.fullmatch(version)
    if match is None:
        raise RuntimeError(f"Invalid version: {version}")
    return int(match.group("major")), int(match.group("minor")), int(match.group("patch"))


def bump_version(version: str, kind: str) -> str:
    """Return the next semantic version for a major, minor, or patch bump."""
    major, minor, patch = parse_version(version)
    if kind == "major":
        return f"{major + 1}.0.0"
    if kind == "minor":
        return f"{major}.{minor + 1}.0"
    if kind == "patch":
        return f"{major}.{minor}.{patch + 1}"
    raise RuntimeError(f"Unknown bump kind: {kind}")


def commit_bump_kind(message: str) -> str | None:
    """Return the bump required by one Conventional Commit message."""
    subject = message.splitlines()[0].strip() if message.strip() else ""
    if RELEASE_SUBJECT.match(subject):
        return None
    if "BREAKING CHANGE:" in message or "BREAKING-CHANGE:" in message:
        return "major"
    match = CONVENTIONAL_COMMIT.match(subject)
    if match is None:
        return None
    if match.group("breaking"):
        return "major"
    commit_type = match.group("type")
    if commit_type == "feat":
        return "minor"
    if commit_type in {"fix", "perf"}:
        return "patch"
    return None


def strongest_bump(messages: list[str]) -> str | None:
    """Return the strongest bump required by a list of commit messages."""
    rank = {"patch": 1, "minor": 2, "major": 3}
    strongest: str | None = None
    for message in messages:
        kind = commit_bump_kind(message)
        if kind is None:
            continue
        if strongest is None or rank[kind] > rank[strongest]:
            strongest = kind
    return strongest


def git_output(*args: str) -> str:
    """Run a git command in the repository root and return stdout."""
    result = subprocess.run(
        ["git", *args],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def git_succeeds(*args: str) -> bool:
    """Return whether a git command exits successfully."""
    result = subprocess.run(
        ["git", *args],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    return result.returncode == 0


def github_release_exists(tag: str) -> bool:
    """Return whether GitHub already has a published release for the tag."""
    result = subprocess.run(
        ["gh", "release", "view", tag],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    return result.returncode == 0


def latest_tag() -> str | None:
    """Return the latest v* tag, if any."""
    tags = git_output("tag", "--list", "v*", "--sort=-v:refname")
    if not tags:
        return None
    return tags.splitlines()[0]


def commits_since(tag: str | None) -> list[str]:
    """Return commit messages since the given tag, newest first."""
    revision = f"{tag}..HEAD" if tag else "HEAD"
    output = git_output("log", revision, "--pretty=format:%B%x1e")
    if not output:
        return []
    return [message.strip() for message in output.split("\x1e") if message.strip()]


def planned_release() -> tuple[str, str] | None:
    """Return the next version and tag when Conventional Commits require a release."""
    current = project_version()
    tag = latest_tag()
    tagged_version = tag[1:] if tag and tag.startswith("v") else None
    if tagged_version == current:
        kind = strongest_bump(commits_since(tag))
        if kind is None:
            return None
        version = bump_version(current, kind)
        return version, f"v{version}"
    if tagged_version is None:
        return current, f"v{current}"
    if parse_version(current) > parse_version(tagged_version):
        return current, f"v{current}"
    raise RuntimeError(
        f"Project version {current} is behind the latest tag {tag}. "
        "Bump the version or restore the tagged commit."
    )


def replace_project_version(version: str) -> None:
    """Write the version into pyproject.toml and src/flow/__init__.py."""
    pyproject = PYPROJECT.read_text(encoding="utf-8")
    updated_pyproject, count = re.subn(
        r'(?m)^version = "[^"]+"$',
        f'version = "{version}"',
        pyproject,
        count=1,
    )
    if count != 1:
        raise RuntimeError("Could not update project.version in pyproject.toml")
    PYPROJECT.write_text(updated_pyproject, encoding="utf-8")

    init_text = INIT_FILE.read_text(encoding="utf-8")
    updated_init, count = re.subn(
        r'(?m)^__version__ = "[^"]+"$',
        f'__version__ = "{version}"',
        init_text,
        count=1,
    )
    if count != 1:
        raise RuntimeError("Could not update __version__ in src/flow/__init__.py")
    INIT_FILE.write_text(updated_init, encoding="utf-8")


def release_changelog(version: str, released_on: str | None = None) -> None:
    """Move the Unreleased changelog section under the new version heading."""
    text = CHANGELOG.read_text(encoding="utf-8")
    if VERSION_LIST_FLAG not in text:
        raise RuntimeError("CHANGELOG.md is missing the version list insertion flag")
    date = released_on or datetime.now(UTC).date().isoformat()
    heading = f"## [{version}] - {date}"
    if heading in text:
        return

    unreleased = "## [Unreleased]"
    start = text.find(unreleased)
    if start < 0:
        raise RuntimeError("CHANGELOG.md is missing the Unreleased section")
    flag_at = text.find(VERSION_LIST_FLAG, start)
    if flag_at < 0:
        raise RuntimeError("CHANGELOG.md is missing the version list insertion flag")
    body_start = flag_at + len(VERSION_LIST_FLAG)
    next_heading = re.search(r"(?m)^## \[", text[body_start:])
    body_end = body_start + next_heading.start() if next_heading else len(text)
    body = text[body_start:body_end].strip("\n")
    remainder = text[body_end:].lstrip("\n")
    released_body = f"\n\n{body}\n" if body else "\n"
    updated = f"{text[:flag_at]}{VERSION_LIST_FLAG}\n\n{heading}{released_body}{remainder}"
    CHANGELOG.write_text(updated if updated.endswith("\n") else f"{updated}\n", encoding="utf-8")


def refresh_lockfile() -> None:
    """Rewrite uv.lock so it matches the project version."""
    subprocess.run(["uv", "lock"], cwd=ROOT, check=True)


def apply_release(version: str) -> None:
    """Write the release version into project metadata, changelog, and lockfile."""
    replace_project_version(version)
    release_changelog(version)
    refresh_lockfile()


def write_github_output(values: dict[str, str]) -> None:
    """Write GitHub Actions output values when running in CI."""
    output_path = os.environ.get("GITHUB_OUTPUT")
    if not output_path:
        return
    with Path(output_path).open("a", encoding="utf-8") as handle:
        for key, value in values.items():
            handle.write(f"{key}={value}\n")


def unpublished_current_tag() -> str | None:
    """Return the current version tag when it exists without a GitHub release."""
    tag = f"v{project_version()}"
    if git_succeeds("rev-parse", tag) and not github_release_exists(tag):
        return tag
    return None


def configure_git_identity() -> None:
    """Use the GitHub Actions bot identity for the release commit."""
    git_output("config", "user.name", GIT_AUTHOR_NAME)
    git_output("config", "user.email", GIT_AUTHOR_EMAIL)


def release_files_changed() -> bool:
    """Return whether version metadata or the changelog has uncommitted edits."""
    return not git_succeeds("diff", "--quiet", "--", *RELEASE_FILES)


def prepare_ci_release() -> None:
    """Commit, tag, and emit GitHub Actions outputs for an automatic release."""
    git_output("fetch", "--tags", "--force")
    planned = planned_release()
    version = project_version()
    tag = ""
    released = False

    if planned is not None:
        version, tag = planned
        if project_version() != version:
            apply_release(version)
        released = True
    else:
        unpublished = unpublished_current_tag()
        if unpublished is not None:
            print(f"Rebuilding unpublished tag {unpublished}")
            released = True
            tag = unpublished
            version = project_version()

    if not released:
        write_github_output(
            {
                "released": "false",
                "version": version,
                "tag": "",
                "sha": git_output("rev-parse", "HEAD"),
            }
        )
        print("No release needed")
        return

    configure_git_identity()
    if release_files_changed():
        git_output("add", *RELEASE_FILES)
        git_output("commit", "-m", f"chore(release): {tag} [skip ci]")
        git_output("push", "origin", "HEAD:main")

    if git_succeeds("rev-parse", tag):
        print(f"Tag {tag} already exists")
    else:
        git_output("tag", tag)
        git_output("push", "origin", tag)

    write_github_output(
        {
            "released": "true",
            "version": version,
            "tag": tag,
            "sha": git_output("rev-parse", "HEAD"),
        }
    )


def main() -> None:
    """Print or apply the next automatic release."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Update version files and the changelog for the next release",
    )
    parser.add_argument(
        "--ci",
        action="store_true",
        help="Commit, tag, and write GitHub Actions outputs for a CI release",
    )
    args = parser.parse_args()
    if args.apply and args.ci:
        raise RuntimeError("Use either --apply or --ci, not both")
    if args.ci:
        prepare_ci_release()
        return

    planned = planned_release()
    if planned is None:
        write_github_output({"released": "false", "version": project_version(), "tag": ""})
        print("No release needed")
        return

    version, tag = planned
    if args.apply and project_version() != version:
        apply_release(version)
    write_github_output({"released": "true", "version": version, "tag": tag})
    print(f"{version} {tag}")


if __name__ == "__main__":
    main()
