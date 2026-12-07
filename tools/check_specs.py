"""Step 6 check: the API descriptions (OpenAPI and Arazzo files) are still valid.

Runs Redocly CLI's lint on each changed OpenAPI or Arazzo file. When an OpenAPI
file changes, every Arazzo file is checked too, since a workflow step can name a
call that the change renamed or removed. Warnings count as well as errors.

Redocly's results are compared with the same files at the last commit, so only
problems this change adds are reported. They're compared by where they are in
the file's structure, not by line, so a broken Arazzo step is caught even when
the change was in the OpenAPI file. New problems are printed as
  path line N: severity rule: message
which run_checks.py doesn't filter by changed lines.

Usage: check_specs.py PATH [PATH ...]
Exits 1 if the change adds any problem.
"""

import json
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
SUFFIXES = (".yaml", ".yml", ".json")
SETTINGS = "redocly.yaml"


def kind(text):
    """'openapi', 'arazzo' or None, from the file's top-level keys."""
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError:
        return None
    if isinstance(data, dict):
        for name in ("openapi", "arazzo"):
            if name in data:
                return name
    return None


def tracked_descriptions():
    """Every API description file git knows about, as {path: kind}."""
    listed = subprocess.run(["git", "ls-files"], cwd=REPO_ROOT, capture_output=True, text=True).stdout.split()
    found = {}
    for path in listed:
        if path.endswith(SUFFIXES) and (REPO_ROOT / path).is_file():
            found_kind = kind((REPO_ROOT / path).read_text(errors="replace"))
            if found_kind:
                found[path] = found_kind
    return found


def files_to_check(paths):
    known = tracked_descriptions()
    changed = {}
    for path in paths:
        if path.endswith(SUFFIXES) and (REPO_ROOT / path).is_file():
            found_kind = known.get(path) or kind((REPO_ROOT / path).read_text(errors="replace"))
            if found_kind:
                changed[path] = found_kind
    if "openapi" in changed.values():
        changed.update({p: k for p, k in known.items() if k == "arazzo"})
    return sorted(changed)


def lint(folder, paths):
    """Redocly's problems for these files, as a Counter of (path, rule, pointer, severity, message) -> count,
    and the first line each one is on."""
    present = [p for p in paths if (folder / p).is_file()]
    if not present:
        return Counter(), {}
    done = subprocess.run(["redocly", "lint", "--format=json", *present], cwd=folder, capture_output=True, text=True)
    # One JSON result per file, one after the other
    results, decoder, at = [], json.JSONDecoder(), done.stdout.find("{")
    while at >= 0:
        result, end = decoder.raw_decode(done.stdout, at)
        results.append(result)
        at = done.stdout.find("{", end)
    if not results:
        raise RuntimeError((done.stdout + done.stderr).strip() or "Redocly gave no results")
    problems, lines = Counter(), {}
    for problem in (p for result in results for p in result.get("problems", [])):
        where = (problem.get("location") or [{}])[0]
        key = (
            (where.get("source") or {}).get("ref", "?"),
            problem.get("ruleId", "?"),
            where.get("pointer", ""),
            problem.get("severity", "?"),
            problem.get("message", "").strip(),
        )
        problems[key] += 1
        lines.setdefault(key, (where.get("start") or {}).get("line", "?"))
    return problems, lines


def at_last_commit(paths, folder):
    """Write the last commit's version of the API description files into folder, with today's Redocly settings."""
    if (REPO_ROOT / SETTINGS).is_file():
        shutil.copy(REPO_ROOT / SETTINGS, folder / SETTINGS)
    for path in sorted(set(paths) | set(tracked_descriptions())):
        shown = subprocess.run(["git", "show", f"HEAD:{path}"], cwd=REPO_ROOT, capture_output=True)
        if shown.returncode == 0:
            (folder / path).parent.mkdir(parents=True, exist_ok=True)
            (folder / path).write_bytes(shown.stdout)


def main(argv=None):
    paths = sys.argv[1:] if argv is None else argv
    to_check = files_to_check(paths)
    if not to_check:
        print("No OpenAPI or Arazzo files changed.")
        return 0
    if not shutil.which("redocly"):
        print("Redocly CLI isn't installed. Install it with: npm install -g @redocly/cli")
        return 1

    now, now_lines = lint(REPO_ROOT, to_check)
    with tempfile.TemporaryDirectory() as tmp:
        before_folder = Path(tmp)
        at_last_commit(to_check, before_folder)
        before, _ = lint(before_folder, to_check)

    new = now - before
    for key in sorted(new, key=lambda k: (k[0], now_lines[k] if isinstance(now_lines[k], int) else 0)):
        path, rule, _, severity, message = key
        print(f"{path} line {now_lines[key]}: {severity} {rule}: {message}")
    already = sum((now & before).values())
    if already:
        print(f"Already there before this change, not counted: {already} problem(s).")
    if not new:
        print(f"Checked {', '.join(to_check)}: no new problems.")
    return 1 if new else 0


if __name__ == "__main__":
    sys.exit(main())
