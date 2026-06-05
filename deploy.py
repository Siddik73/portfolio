#!/usr/bin/env python3
"""Upload the static portfolio files to GitHub and deploy them with Vercel.

The script mirrors the requested deployment flow for the Siddik73/phero
repository while remaining safe to run locally: it validates required tokens,
updates existing files instead of failing on reruns, and falls back to the
current working directory when /home/oai/share/phero is not mounted.
"""

from __future__ import annotations

import base64
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

DEFAULT_PROJECT_DIR = Path("/home/oai/share/phero")
REPO_FULL_NAME = "Siddik73/phero"
PROJECT_NAME = "phero"
UPLOAD_EXTENSIONS = {".html", ".css", ".js", ".json", ".svg", ".txt", ".md"}


def project_dir() -> Path:
    """Return the configured build directory, or cwd when the shared path is absent."""
    configured = Path(os.environ.get("PROJECT_DIR", DEFAULT_PROJECT_DIR))
    if configured.exists():
        return configured
    return Path.cwd()


def read_build_files(directory: Path) -> dict[str, str]:
    """Read deployable files from the build directory, including asset subfolders."""
    file_contents: dict[str, str] = {}
    ignored_parts = {".git", "node_modules", "__pycache__"}
    for path in sorted(directory.rglob("*")):
        if any(part in ignored_parts for part in path.parts):
            continue
        if path.is_file() and path.suffix.lower() in UPLOAD_EXTENSIONS:
            relative_path = path.relative_to(directory).as_posix()
            file_contents[relative_path] = path.read_text(encoding="utf-8")
    return file_contents


def github_request(method: str, endpoint: str, token: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Call the GitHub REST API using only Python's standard library."""
    url = f"https://api.github.com{endpoint}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        body = response.read().decode("utf-8")
        return json.loads(body) if body else {}


def github_request_optional(method: str, endpoint: str, token: str, payload: dict[str, Any] | None = None) -> dict[str, Any] | None:
    """Return None for 404 responses so callers can create missing files."""
    try:
        return github_request(method, endpoint, token, payload)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


def upsert_file(repository: str, path: str, content: str, message: str, token: str) -> None:
    """Create or update a file in a GitHub repository."""
    encoded_path = urllib.parse.quote(path)
    endpoint = f"/repos/{repository}/contents/{encoded_path}"
    existing = github_request_optional("GET", endpoint, token)
    payload: dict[str, Any] = {
        "message": message,
        "content": base64.b64encode(content.encode("utf-8")).decode("ascii"),
    }
    if existing and existing.get("sha"):
        payload["sha"] = existing["sha"]
    github_request("PUT", endpoint, token, payload)


def upload_to_github(files: dict[str, str]) -> None:
    """Upload each build file to the configured GitHub repository."""
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        print("Skipping GitHub upload: set GITHUB_TOKEN or GH_TOKEN.")
        return

    github_request("GET", f"/repos/{REPO_FULL_NAME}", token)
    for filename, content in files.items():
        upsert_file(
            REPO_FULL_NAME,
            filename,
            content,
            f"Add {filename} for initial deployment",
            token,
        )
        print(f"Uploaded {filename} to {REPO_FULL_NAME}")


def deploy_with_vercel(directory: Path) -> str | None:
    """Run a production Vercel deployment when VERCEL_TOKEN is available."""
    if not os.environ.get("VERCEL_TOKEN"):
        print("Skipping Vercel deploy: set VERCEL_TOKEN.")
        return None

    result = subprocess.run(
        ["npx", "vercel", "--prod", "--yes", "--name", PROJECT_NAME],
        capture_output=True,
        text=True,
        cwd=directory,
        env=os.environ,
        check=False,
    )
    print(result.stdout)
    if result.returncode != 0:
        print(result.stderr, file=sys.stderr)
        raise SystemExit(result.returncode)

    match = re.search(r"Production:\s*(https://\S+)", result.stdout)
    live_url = match.group(1) if match else None
    if live_url:
        print(f"Live site: {live_url}")
    return live_url


def main() -> None:
    directory = project_dir()
    files = read_build_files(directory)
    if "vercel.json" not in files:
        files["vercel.json"] = json.dumps(
            {"rewrites": [{"source": "/", "destination": "/index.html"}]},
            indent=2,
        )
    if not files:
        raise SystemExit(f"No deployable files found in {directory}")

    print(f"Using project directory: {directory}")
    upload_to_github(files)
    deploy_with_vercel(directory)


if __name__ == "__main__":
    main()
