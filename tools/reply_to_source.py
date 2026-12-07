"""Step 8: reply where the request came from, with the pull request link.

For a GitHub issue, comments on the issue. With --no-pull-request, also closes
the issue if close_issues_automatically is on. For a manual run, the pull request is
the reply, so nothing is posted.

Usage: reply_to_source.py --body-file PATH
Reads .tmp/request.json to know where the request came from.
"""

import argparse
import json
import sys
from pathlib import Path

import github_access
import settings as settings_file

REPO_ROOT = Path(__file__).resolve().parent.parent
REQUEST = REPO_ROOT / ".tmp" / "request.json"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--body-file", required=True)
    parser.add_argument(
        "--no-pull-request", action="store_true",
        help="this run opened no pull request (nothing to change, or not a docs issue)",
    )
    args = parser.parse_args(argv)

    request = json.loads(REQUEST.read_text())
    if request["source"] == "github_issue":
        comment = github_access.comment_on_issue(request["number"], Path(args.body_file).read_text())
        print(comment["html_url"])
        if args.no_pull_request and settings_file.load()["close_issues_automatically"]:
            github_access.close_issue(request["number"])
            print(f"Closed issue #{request['number']}.")
    else:
        print("Manual run: the pull request is the reply. Nothing posted.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
