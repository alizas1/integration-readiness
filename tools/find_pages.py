"""Step 3: list every docs page that mentions the request's subject.

Searches every .md and .mdx file in the docs folder for each term, ignoring
case. Folders listed in exclude_folders, and folders whose names start with a
dot, are left out. Pages are listed with the most matches first. The agent still reads each
page in full; this only makes sure no page is missed.

Usage: find_pages.py "term one" "term two" ...
Prints JSON: [{"page": "...", "matches": N, "lines": [[line_number, "text"], ...]}]
"""

import argparse
import json
import sys
from pathlib import Path

import settings as settings_file

REPO_ROOT = Path(__file__).resolve().parent.parent
MAX_LINES_PER_PAGE = 10


def search(folder, terms, exclude_folders=()):
    terms = [t.lower() for t in terms if t.strip()]
    results = []
    for page in settings_file.doc_pages(folder, exclude_folders):
        lines = []
        count = 0
        for number, line in enumerate(page.read_text(errors="replace").splitlines(), 1):
            hits = sum(line.lower().count(term) for term in terms)
            if hits:
                count += hits
                if len(lines) < MAX_LINES_PER_PAGE:
                    lines.append([number, line.strip()[:200]])
        if count:
            results.append({"page": str(page.relative_to(REPO_ROOT)), "matches": count, "lines": lines})
    results.sort(key=lambda r: -r["matches"])
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("terms", nargs="+")
    args = parser.parse_args(argv)

    settings = settings_file.load()
    print(json.dumps(search(settings_file.docs_folder(settings), args.terms, settings.get("exclude_folders", [])), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
