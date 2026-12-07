"""Step 6: run every check in docs_assistant.yml that has a command and is turned on.

Replaces {files} in each command with the changed pages, separated by spaces,
and {files_with_commas} with the same list separated by commas. Pages that were
removed only go to {removed_files}, which the link check uses to find links
still pointing at them. When a check reports
problems as  path:line:...  only problems on lines this change touched are
kept, so problems that were already there don't count against the draft.
Problems on lines the change didn't touch are returned as already_there, for a
note in the pull request. Checks without a command (the reviews) are listed for the agent to do.

Usage: run_checks.py PATH [PATH ...]
Prints JSON: {"passed": bool, "checks": {...}, "reviews": [...]}
Exits 1 if any check still fails.
"""

import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

import settings as settings_file

REPO_ROOT = Path(__file__).resolve().parent.parent
LOCATED = re.compile(r"^(?P<path>[^:\s]+):(?P<line>\d+):")


def changed_lines(path):
    """Line numbers this change added or edited in a file, compared with the last commit.
    None means the whole file is new or the comparison isn't possible."""
    if not (REPO_ROOT / path).exists():
        return None  # a removed page: every problem about it counts
    tracked = subprocess.run(["git", "ls-files", "--error-unmatch", path], cwd=REPO_ROOT, capture_output=True)
    if tracked.returncode != 0:
        return None
    diff = subprocess.run(
        ["git", "diff", "--unified=0", "HEAD", "--", path],
        cwd=REPO_ROOT, capture_output=True, text=True,
    ).stdout
    lines = set()
    for match in re.finditer(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@", diff, re.M):
        start, count = int(match.group(1)), int(match.group(2) or 1)
        lines.update(range(start, start + count))
    return lines


def keep_new_problems(output, cache):
    kept, already, located = [], [], 0
    for line in output.splitlines():
        match = LOCATED.match(line)
        if not match:
            kept.append(line)
            continue
        located += 1
        path = match.group("path")
        if path not in cache:
            cache[path] = changed_lines(path)
        lines = cache[path]
        if lines is None or int(match.group("line")) in lines:
            kept.append(line)
        else:
            already.append(line)
    return kept, already, located


DOC_DETECTIVE_RESULTS = REPO_ROOT / ".tmp" / "doc-detective" / ".doc-detective" / "runs"


def doc_detective_problems(paths):
    """Doc Detective doesn't report problems as path:line, so read its latest results
    file and turn each failed link check into  path:line: message.
    Returns None if the results can't be read."""
    runs = sorted(DOC_DETECTIVE_RESULTS.glob("*/testResults.json"), key=lambda f: f.stat().st_mtime)
    if not runs:
        return None
    failed = []

    def walk(item):
        if isinstance(item, dict):
            if "checkLink" in item and item.get("result") == "FAIL":
                failed.append(item)
                return
            for value in item.values():
                walk(value)
        elif isinstance(item, list):
            for value in item:
                walk(value)

    walk(json.loads(runs[-1].read_text()))
    problems = []
    for step in failed:
        link = step["checkLink"]
        url = link["url"] if isinstance(link, dict) else link
        line = (step.get("location") or {}).get("line")
        where = None
        for path in paths:
            page = REPO_ROOT / path
            if line and page.is_file():
                lines = page.read_text(errors="replace").splitlines()
                if line <= len(lines) and url in lines[line - 1]:
                    where = f"{path}:{line}:"
                    break
        if where is None:
            return None  # can't place every failure, so count them all
        problems.append(f"{where} {url}: {step.get('resultDescription', 'failed')}")
    return problems


def run(paths, settings):
    cache, results, reviews, passed = {}, {}, [], True
    existing = [p for p in paths if (REPO_ROOT / p).exists()]
    removed = [p for p in paths if not (REPO_ROOT / p).exists()]
    files = " ".join(shlex.quote(p) for p in existing)
    files_with_commas = shlex.quote(",".join(existing))
    removed_files = " ".join(shlex.quote(p) for p in removed)
    for name, check in settings["checks"].items():
        if not check.get("run", True):
            continue
        if "command" not in check:
            reviews.append(name)
            continue
        if not existing and "{removed_files}" not in check["command"]:
            results[name] = {"passed": True, "output": "No changed pages to check.", "already_there": ""}
            continue
        command = (
            check["command"]
            .replace("{files_with_commas}", files_with_commas)
            .replace("{removed_files}", removed_files)
            .replace("{files}", files)
        )
        done = subprocess.run(command, shell=True, cwd=REPO_ROOT, capture_output=True, text=True)
        output = (done.stdout + done.stderr).strip()
        if "doc-detective" in command and ("No tests ran" in output or "No tests found" in output):
            # Nothing to test, such as a page with no web addresses: that's a pass.
            results[name] = {"passed": True, "output": "No web addresses to check.", "already_there": ""}
            continue
        if "doc-detective" in command and done.returncode != 0:
            located_failures = doc_detective_problems(paths)
            if located_failures is not None:
                output = "\n".join(located_failures)
        kept, already, located = keep_new_problems(output, cache)
        failed = done.returncode != 0 and (located == 0 or any(LOCATED.match(k) for k in kept))
        passed = passed and not failed
        results[name] = {
            "passed": not failed,
            "output": "\n".join(kept)[-4000:],
            "already_there": "\n".join(already)[-4000:],
        }
    return {"passed": passed, "checks": results, "reviews": reviews}


def main(argv=None):
    paths = sys.argv[1:] if argv is None else argv
    report = run(paths, settings_file.load())
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
