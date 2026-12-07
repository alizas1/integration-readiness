"""Shared way for every tool to reach GitHub.

Uses the GitHub CLI (`gh`) when it's installed and signed in. Otherwise uses a
GitHub token from the GITHUB_TOKEN environment variable or the `.env` file.
"""

import json
import os
import re
import shutil
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
API = "https://api.github.com"


class GitHubError(RuntimeError):
    pass


def _gh_signed_in():
    if not shutil.which("gh"):
        return False
    result = subprocess.run(["gh", "auth", "status"], capture_output=True, text=True)
    return result.returncode == 0


def _token():
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        return token
    env_file = REPO_ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            if line.strip().startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return None


def api(method, path, data=None):
    """Call the GitHub REST API. `path` is like 'repos/owner/name/issues/1'."""
    if _gh_signed_in():
        cmd = ["gh", "api", "-X", method, path]
        payload = None
        if data is not None:
            cmd += ["--input", "-"]
            payload = json.dumps(data)
        result = subprocess.run(cmd, input=payload, capture_output=True, text=True)
        if result.returncode != 0:
            raise GitHubError(result.stderr.strip() or result.stdout.strip())
        return json.loads(result.stdout) if result.stdout.strip() else None

    token = _token()
    if not token:
        raise GitHubError(
            "No way to reach GitHub: sign in with `gh auth login`, "
            "or save a GITHUB_TOKEN in .env."
        )
    body = json.dumps(data).encode() if data is not None else None
    request = urllib.request.Request(
        f"{API}/{path}",
        data=body,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(request) as response:
            text = response.read().decode()
    except urllib.error.HTTPError as error:
        raise GitHubError(f"{error.code} {error.read().decode()}") from error
    return json.loads(text) if text.strip() else None


def repo():
    """The 'owner/name' of this repo, from GITHUB_REPOSITORY or the origin remote."""
    if os.environ.get("GITHUB_REPOSITORY"):
        return os.environ["GITHUB_REPOSITORY"]
    url = subprocess.run(
        ["git", "remote", "get-url", "origin"],
        capture_output=True, text=True, cwd=REPO_ROOT,
    ).stdout.strip()
    match = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?$", url)
    if not match:
        raise GitHubError(f"Can't tell which GitHub repo this is from the remote: {url!r}")
    return match.group(1)


def repo_info():
    return api("GET", f"repos/{repo()}")


def get_issue(number):
    return api("GET", f"repos/{repo()}/issues/{number}")


def comment_on_issue(number, body):
    return api("POST", f"repos/{repo()}/issues/{number}/comments", {"body": body})


def create_issue(title, body):
    return api("POST", f"repos/{repo()}/issues", {"title": title, "body": body})


def close_issue(number):
    return api("PATCH", f"repos/{repo()}/issues/{number}", {"state": "closed"})


def create_pull_request(head, base, title, body, draft=False):
    return api(
        "POST",
        f"repos/{repo()}/pulls",
        {"head": head, "base": base, "title": title, "body": body, "draft": draft},
    )
