"""Step 7: put the drafted changes on a new branch and open a pull request.

If close_issues_automatically is on and the request was a GitHub issue, the
description ends with "Closes #N", so GitHub closes the issue when the pull
request is merged. Opens a draft pull request when --draft is given (a check still fails after
fixing). Switches back to the branch it started on afterward.

Usage: open_pr.py --title "..." --body-file PATH [--draft] PATH [PATH ...]
The paths are the files Docs Assistant changed, added or removed.
Prints the pull request's link.
"""

import argparse
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import json

import github_access
import settings as settings_file

REPO_ROOT = Path(__file__).resolve().parent.parent
BOT_NAME = "github-actions[bot]"
BOT_EMAIL = "41898282+github-actions[bot]@users.noreply.github.com"
DRAFT_NOTE = "**Draft:** some checks still fail after fixing. See the check results below.\n\n"


def git(*args):
    result = subprocess.run(["git", *args], cwd=REPO_ROOT, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def identity_args():
    """Use the machine's git identity; fall back to the GitHub Actions bot without changing git config."""
    name = subprocess.run(["git", "config", "user.name"], cwd=REPO_ROOT, capture_output=True, text=True).stdout.strip()
    if name:
        return []
    return ["-c", f"user.name={BOT_NAME}", "-c", f"user.email={BOT_EMAIL}"]


def branch_name(title):
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:40] or "change"
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    return f"docs-assistant/{slug}-{stamp}"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--title", required=True)
    parser.add_argument("--body-file", required=True)
    parser.add_argument("--draft", action="store_true")
    parser.add_argument("paths", nargs="+")
    args = parser.parse_args(argv)

    start = git("rev-parse", "--abbrev-ref", "HEAD")
    base = github_access.repo_info()["default_branch"]
    branch = branch_name(args.title)

    git("checkout", "-b", branch)
    try:
        for path in args.paths:
            if (REPO_ROOT / path).exists():
                git("add", "-A", "--", path)
            else:  # a removed page, whether or not git already knows it's gone
                git("rm", "--cached", "--ignore-unmatch", "-q", "--", path)
        git(*identity_args(), "commit", "-m", args.title)
        git("push", "-u", "origin", branch)
        body = Path(args.body_file).read_text()
        request_file = REPO_ROOT / ".tmp" / "request.json"
        if request_file.exists() and settings_file.load()["close_issues_automatically"]:
            request = json.loads(request_file.read_text())
            if request.get("source") == "github_issue":
                body += f"\n\nCloses #{request['number']}\n"
        try:
            pull = github_access.create_pull_request(
                head=branch, base=base, title=args.title, body=body, draft=args.draft,
            )
        except github_access.GitHubError as error:
            if not args.draft or "draft" not in str(error).lower():
                raise
            # Draft pull requests aren't available for this repo (for example a private
            # repo on a free plan), so open a normal one marked as a draft.
            pull = github_access.create_pull_request(
                head=branch, base=base, title=f"Draft: {args.title}",
                body=DRAFT_NOTE + body, draft=False,
            )
    finally:
        git("checkout", start)

    # The pull request is open and its branch is on GitHub, so the local copy isn't needed.
    # If anything failed above, the branch is kept so no drafted change is lost.
    subprocess.run(["git", "branch", "-D", branch], cwd=REPO_ROOT, capture_output=True)

    print(pull["html_url"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
