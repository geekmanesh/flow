"""Upload release artifacts and attach them to a GitLab release."""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST_DIR = ROOT / "dist"
PYTHON_DIST_DIR = DIST_DIR / "python"
PACKAGE_NAME = "flow"


def required_env(name: str) -> str:
    """Return a required environment variable."""
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"{name} is required")
    return value


def api_request(
    method: str,
    url: str,
    *,
    headers: dict[str, str],
    data: bytes | None = None,
    content_type: str | None = None,
) -> tuple[int, bytes]:
    """Perform an HTTP request and return status plus body."""
    request_headers = dict(headers)
    if content_type is not None:
        request_headers["Content-Type"] = content_type
    request = urllib.request.Request(url, data=data, headers=request_headers, method=method)
    try:
        with urllib.request.urlopen(request) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()


def job_headers() -> dict[str, str]:
    """Return headers for GitLab job-token authenticated requests."""
    return {"JOB-TOKEN": required_env("CI_JOB_TOKEN")}


def private_headers() -> dict[str, str]:
    """Return headers for GitLab private-token authenticated requests."""
    token = os.environ.get("GITLAB_TOKEN") or os.environ.get("CI_JOB_TOKEN")
    if not token:
        raise RuntimeError("GITLAB_TOKEN or CI_JOB_TOKEN is required")
    if os.environ.get("GITLAB_TOKEN"):
        return {"PRIVATE-TOKEN": token}
    return {"JOB-TOKEN": token}


def project_api() -> str:
    """Return the GitLab API root for the current project."""
    project_id = urllib.parse.quote(required_env("CI_PROJECT_ID"), safe="")
    return f"{required_env('CI_API_V4_URL')}/projects/{project_id}"


def release_version() -> str:
    """Return the version string for the current tag."""
    tag = required_env("CI_COMMIT_TAG")
    return tag[1:] if tag.startswith("v") else tag


def generic_package_url(filename: str) -> str:
    """Return the Generic Package Registry URL for a release file."""
    version = urllib.parse.quote(release_version(), safe="")
    encoded_name = urllib.parse.quote(filename, safe="")
    return f"{project_api()}/packages/generic/{PACKAGE_NAME}/{version}/{encoded_name}"


def upload_generic(path: Path) -> str:
    """Upload one file to the Generic Package Registry and return its URL."""
    url = generic_package_url(path.name)
    status, body = api_request(
        "PUT",
        url,
        headers=job_headers(),
        data=path.read_bytes(),
        content_type="application/octet-stream",
    )
    if status not in {200, 201}:
        raise RuntimeError(f"Failed to upload {path.name}: HTTP {status} {body!r}")
    print(f"uploaded {path.name}")
    return url


def release_notes() -> str:
    """Return release notes from the tagged changelog when available."""
    changelog = ROOT / "CHANGELOG.md"
    if not changelog.exists():
        return f"Release {required_env('CI_COMMIT_TAG')}"
    return changelog.read_text(encoding="utf-8")


def ensure_release() -> None:
    """Create the GitLab release when semantic-release has not created it yet."""
    tag = required_env("CI_COMMIT_TAG")
    url = f"{project_api()}/releases/{urllib.parse.quote(tag, safe='')}"
    status, _body = api_request("GET", url, headers=private_headers())
    if status == 200:
        print(f"release {tag} already exists")
        return

    payload = json.dumps(
        {
            "name": tag,
            "tag_name": tag,
            "description": release_notes(),
        }
    ).encode()
    status, body = api_request(
        "POST",
        f"{project_api()}/releases",
        headers=private_headers(),
        data=payload,
        content_type="application/json",
    )
    if status not in {200, 201}:
        raise RuntimeError(f"Failed to create release {tag}: HTTP {status} {body!r}")
    print(f"created release {tag}")


def attach_link(name: str, url: str, link_type: str = "package") -> None:
    """Attach a download link to the current GitLab release."""
    tag = urllib.parse.quote(required_env("CI_COMMIT_TAG"), safe="")
    payload = json.dumps({"name": name, "url": url, "link_type": link_type}).encode()
    status, body = api_request(
        "POST",
        f"{project_api()}/releases/{tag}/assets/links",
        headers=private_headers(),
        data=payload,
        content_type="application/json",
    )
    if status in {200, 201}:
        print(f"linked {name}")
        return
    if status == 409:
        print(f"link already exists for {name}")
        return
    raise RuntimeError(f"Failed to attach {name}: HTTP {status} {body!r}")


def desktop_artifacts() -> list[Path]:
    """Return desktop archives and checksums from dist/."""
    patterns = (
        "flow-*-linux-*.tar.gz",
        "flow-*-linux-*.tar.gz.sha256",
        "flow-*-windows-*.zip",
        "flow-*-windows-*.zip.sha256",
        "flow-*-macos-*.zip",
        "flow-*-macos-*.zip.sha256",
    )
    found: list[Path] = []
    for pattern in patterns:
        found.extend(sorted(DIST_DIR.glob(pattern)))
    return found


def python_artifacts() -> list[Path]:
    """Return built wheels and source distributions."""
    if not PYTHON_DIST_DIR.exists():
        return []
    return sorted(PYTHON_DIST_DIR.glob("flow-*"))


def main() -> None:
    """Upload CI artifacts and publish GitLab release links."""
    if not DIST_DIR.exists():
        raise RuntimeError("dist/ is missing; build jobs must run first")

    ensure_release()

    for path in desktop_artifacts() + python_artifacts():
        url = upload_generic(path)
        link_type = "package" if path.suffix in {".gz", ".zip", ".whl"} else "other"
        attach_link(path.name, url, link_type=link_type)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(exc, file=sys.stderr)
        raise SystemExit(1) from exc
