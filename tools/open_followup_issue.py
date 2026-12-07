"""Open a follow-up issue: for a page that already mixed kinds of docs (step 5),
or for a problem noticed outside the request when noticed_problems is open_issues.

Usage: open_followup_issue.py --title "..." --body-file PATH
Prints the new issue's link.
"""

import argparse
import sys
from pathlib import Path

import github_access


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--title", required=True)
    parser.add_argument("--body-file", required=True)
    args = parser.parse_args(argv)

    issue = github_access.create_issue(args.title, Path(args.body_file).read_text())
    print(issue["html_url"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
