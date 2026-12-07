"""Step 6 check: links and navigation still work, and redirects are in place.

For each changed page that exists, checks that every link to another page in
the docs folder points to a page that exists (or has a redirect), whether the
link is a site address (/docs/...) or a file path (./setup.md, ../guides/).
A link to a heading (#step-2, ./setup.md#step-2) must match a heading or
anchor on that page. Links to other parts of the site, such as /tutorials/...,
are checked against the live site at published_site_url, if it's set. For each
page that was removed or moved, checks that no page still links to it without a
redirect. Links to web addresses are left to the doc_tests check. Pages in
folders listed in exclude_folders, or in folders whose names start with a dot,
aren't checked.

Usage: check_links.py PATH [PATH ...]
Prints one problem per line as  path:line: message  and exits 1 if any.
"""

import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import redirects as redirects_file
import settings as settings_file

REPO_ROOT = Path(__file__).resolve().parent.parent
PAGE_SUFFIXES = (".mdx", ".md")

# Markdown links [text](target) and JSX/HTML href="target" / to="target"
LINK = re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)|\b(?:href|to)=[\"']([^\"']+)[\"']")
# A link with a scheme (https:, mailto:) or to another host (//example.com)
WEB_ADDRESS = re.compile(r"^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|//)")
HEADING = re.compile(r"^#{1,6}\s+(.*?)(?:\s+#+)?\s*$")
CUSTOM_ID = re.compile(r"\s*\{#([^}\s]+)\}$")
HTML_ID = re.compile(r"\b(?:id|name)=[\"']([^\"']+)[\"']")
FENCE = re.compile(r"^\s*(```|~~~)")


def url_prefix(settings):
    """The address prefix the docs folder is published under, e.g. /docs/."""
    return settings.get("docs_url_prefix", "/docs/")


def load_redirects(settings):
    path = settings.get("redirects_file")
    if not path:
        return {}
    return redirects_file.read(REPO_ROOT / path)


def page_for(target, docs, prefix):
    """The file a site-relative link points to, or None if it's outside the docs folder."""
    target = target.split("#", 1)[0].split("?", 1)[0].rstrip("/")
    if not target.startswith(prefix.rstrip("/")):
        return None
    rest = target[len(prefix.rstrip("/")):].lstrip("/")
    top = rest.split("/", 1)[0]
    if not top or not (docs / top).is_dir() and not any((docs / (top + s)).exists() for s in PAGE_SUFFIXES):
        return None  # a part of the site that isn't in this docs folder
    candidates = [docs / (rest + s) for s in PAGE_SUFFIXES] + [docs / rest / ("index" + s) for s in PAGE_SUFFIXES]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0]


def slug(text):
    """A heading's anchor, the way GitHub makes it: Step 2: Start -> step-2-start."""
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[^\w\- ]", "", text.strip().lower())
    return text.replace(" ", "-")


def anchors_in(page):
    """Every anchor a link can point to on a page: its headings and any id="..."."""
    found, counts, in_fence = set(), {}, False
    for line in page.read_text(errors="replace").splitlines():
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        found.update(HTML_ID.findall(line))
        heading = HEADING.match(line)
        if not heading:
            continue
        text = heading.group(1)
        custom = CUSTOM_ID.search(text)
        if custom:
            found.add(custom.group(1))
            text = text[:custom.start()]
        base = slug(text)
        n = counts.get(base, 0)
        counts[base] = n + 1
        found.add(base if n == 0 else f"{base}-{n}")
    return found


def file_for(target, page):
    """The file a relative link (./setup.md, ../guides/) points to, found or not."""
    path = urllib.parse.unquote(target.split("#", 1)[0].split("?", 1)[0])
    if not path:
        return page
    linked = (page.parent / path).resolve()
    if linked.is_file():
        return linked
    if linked.is_dir():
        for name in ("index", "README"):
            for suffix in PAGE_SUFFIXES:
                if (linked / (name + suffix)).exists():
                    return linked / (name + suffix)
        return linked
    for suffix in PAGE_SUFFIXES:
        if linked.with_name(linked.name + suffix).exists():
            return linked.with_name(linked.name + suffix)
    return linked


def missing_anchor(target, linked):
    """The anchor in target, if linked is a page that has no such heading or id."""
    anchor = urllib.parse.unquote(target.split("#", 1)[1]) if "#" in target else ""
    if not anchor or linked.suffix not in PAGE_SUFFIXES or not linked.is_file():
        return None
    return None if anchor in anchors_in(linked) else anchor


def live_status(url):
    """The HTTP status for a page on the live site, or None if it couldn't be reached."""
    request = urllib.request.Request(url, headers={"User-Agent": "docs-assistant-link-check"})
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            return response.status
    except urllib.error.HTTPError as error:
        return error.code
    except (urllib.error.URLError, TimeoutError, OSError):
        return None


def check_live(targets, site, fetch=live_status):
    """Check site links against the live site. Returns {target: status or None}."""
    unique = sorted({t.split("#", 1)[0] for t in targets})
    with ThreadPoolExecutor(max_workers=8) as pool:
        statuses = pool.map(lambda t: fetch(site.rstrip("/") + t), unique)
    return dict(zip(unique, statuses))


def address_for(page, docs, prefix):
    rel = page.relative_to(docs).with_suffix("")
    if rel.name == "index":
        rel = rel.parent
    return (prefix.rstrip("/") + "/" + rel.as_posix()).rstrip("/")


def links_in(page):
    for number, line in enumerate(page.read_text(errors="replace").splitlines(), 1):
        for match in LINK.finditer(line):
            yield number, match.group(1) or match.group(2)


def check(paths, settings, fetch=live_status):
    docs = settings_file.docs_folder(settings).resolve()
    exclude = settings.get("exclude_folders", [])
    site = settings.get("published_site_url") or ""
    outside = []  # (page, line, target) for links to other parts of the site
    prefix = url_prefix(settings)
    redirects = load_redirects(settings)
    problems = []

    for raw in paths:
        page = (REPO_ROOT / raw).resolve()
        if page.suffix not in PAGE_SUFFIXES or docs not in page.parents:
            continue
        if settings_file.is_excluded(page, docs, exclude):
            continue
        rel = page.relative_to(REPO_ROOT)
        if page.exists():
            for number, target in links_in(page):
                if WEB_ADDRESS.match(target):
                    continue
                if target.startswith("/"):
                    linked = page_for(target, docs, prefix)
                    if linked is None:
                        if site:
                            outside.append((rel, number, target))
                        continue
                    address = target.split("#")[0].rstrip("/")
                else:
                    linked = file_for(target, page)
                    address = address_for(linked, docs, prefix) if docs in linked.parents else None
                if not linked.exists():
                    if address not in redirects:
                        problems.append(f"{rel}:{number}: links to {target}, which doesn't exist and has no redirect")
                    continue
                anchor = missing_anchor(target, linked)
                if anchor:
                    where = "this page" if linked == page else linked.relative_to(REPO_ROOT)
                    problems.append(f"{rel}:{number}: links to {target}, but {where} has no heading or anchor #{anchor}")
        else:
            address = address_for(page, docs, prefix)
            if address in redirects:
                continue
            problems.append(f"{rel}:1: was removed or moved, but has no redirect from {address}")
            for other in settings_file.doc_pages(docs, exclude, PAGE_SUFFIXES):
                for number, target in links_in(other):
                    if WEB_ADDRESS.match(target) or target.startswith("#"):
                        continue
                    if target.startswith("/"):
                        points_here = target.split("#")[0].split("?")[0].rstrip("/") == address
                    else:
                        linked = file_for(target, other)
                        points_here = linked in (page, page.with_suffix(""))
                    if points_here:
                        problems.append(
                            f"{other.relative_to(REPO_ROOT)}:{number}: links to {target}, "
                            f"which was removed or moved and has no redirect"
                        )
    if outside:
        statuses = check_live([t for _, _, t in outside], site, fetch)
        unreachable = False
        for rel, number, target in outside:
            status = statuses[target.split("#", 1)[0]]
            if status is None:
                unreachable = True
            elif status >= 400:
                problems.append(f"{rel}:{number}: links to {target}, which returns {status} on {site}")
        if unreachable:
            print(f"Note: couldn't reach {site} for some links, so they weren't checked.")
    return problems


def main(argv=None):
    paths = sys.argv[1:] if argv is None else argv
    problems = check(paths, settings_file.load())
    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
