"""Step 1: check who opened a GitHub issue.

If only_run_for_owner is on in docs_assistant.yml and the issue wasn't opened by
the repo owner, post the reply and report that the run should stop.

Usage: check_requester.py --issue NUMBER
Prints JSON: {"runs": true|false, "author": "...", "owner": "..."}
"""

import argparse
import json
import sys

import github_access
import settings as settings_file

# Where the reply points people: the setup guide.
SETUP_GUIDE = "https://github.com/{repo}/blob/main/SETUP.md"

REPLY = (
    "Thanks for trying Docs Assistant! To see it run, copy it into your own repo "
    "and follow the instructions in the [setup guide]({link})."
)


def decide(author, owner, only_run_for_owner):
    return (not only_run_for_owner) or author.lower() == owner.lower()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--issue", type=int, required=True)
    args = parser.parse_args(argv)

    settings = settings_file.load()
    issue = github_access.get_issue(args.issue)
    author = issue["user"]["login"]
    owner = github_access.repo_info()["owner"]["login"]
    runs = decide(author, owner, settings["only_run_for_owner"])

    if not runs:
        link = SETUP_GUIDE.format(repo=github_access.repo())
        github_access.comment_on_issue(args.issue, REPLY.format(link=link))

    print(json.dumps({"runs": runs, "author": author, "owner": owner}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
