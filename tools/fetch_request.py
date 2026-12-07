"""Step 2: turn the trigger into one request, saved as .tmp/request.json.

Usage:
  fetch_request.py --issue NUMBER     a GitHub issue
  fetch_request.py --text "..."       the text typed for a manual run
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import github_access

REPO_ROOT = Path(__file__).resolve().parent.parent
OUTPUT = REPO_ROOT / ".tmp" / "request.json"


def from_issue(issue):
    return {
        "source": "github_issue",
        "number": issue["number"],
        "title": issue["title"],
        "text": issue.get("body") or "",
        "author": issue["user"]["login"],
        "link": issue["html_url"],
    }


def from_text(text):
    return {
        "source": "manual_run",
        "number": None,
        "title": text.strip().splitlines()[0][:100] if text.strip() else "",
        "text": text,
        "author": None,
        "link": None,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--issue", type=int)
    group.add_argument("--text")
    args = parser.parse_args(argv)

    if args.issue is not None:
        request = from_issue(github_access.get_issue(args.issue))
    else:
        request = from_text(args.text)
    request["received"] = datetime.now(timezone.utc).isoformat(timespec="seconds")

    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(request, indent=2))
    print(json.dumps(request, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
