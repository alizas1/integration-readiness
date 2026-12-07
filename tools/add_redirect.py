"""Step 5: add a redirect for a removed or moved page.

Writes to the file named by redirects_file in docs_assistant.yml, in that file's
format (Vercel, Netlify, Mintlify, or Docs Assistant's plain list).

Usage: add_redirect.py --from OLD_ADDRESS --to NEW_ADDRESS
"""

import argparse
import sys
from pathlib import Path

import redirects
import settings as settings_file

REPO_ROOT = Path(__file__).resolve().parent.parent


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from", dest="old", required=True)
    parser.add_argument("--to", dest="new", required=True)
    args = parser.parse_args(argv)

    settings = settings_file.load()
    path = settings.get("redirects_file")
    if not path:
        print("No redirects_file in docs_assistant.yml.")
        return 1
    redirects.add(REPO_ROOT / path, args.old, args.new)
    kind = redirects.file_format(path)
    print(f"Added {args.old} -> {args.new} to {path} ({kind}).")
    if kind == "plain":
        print("This file isn't read by a website. Add the redirect where the site reads redirects too.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
