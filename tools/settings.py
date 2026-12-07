"""Reads docs_assistant.yml, the settings file at the top of the repo."""

from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
SETTINGS_FILE = REPO_ROOT / "docs_assistant.yml"


def load(path=SETTINGS_FILE):
    with open(path) as f:
        settings = yaml.safe_load(f) or {}
    settings.setdefault("docs_folder", "docs")
    settings.setdefault("only_run_for_owner", True)
    settings.setdefault("close_issues_automatically", True)
    settings.setdefault("noticed_problems", "open_issues")
    settings.setdefault("checks", {})
    settings.setdefault("exclude_folders", [])
    return settings


def docs_folder(settings):
    return REPO_ROOT / settings["docs_folder"]


def is_excluded(page, folder, exclude_folders=()):
    """True if a page is in a folder that isn't docs: one whose name starts with a dot
    (.venv, .tmp, .git), or one listed in exclude_folders, relative to the docs folder."""
    rel = Path(page).resolve().relative_to(Path(folder).resolve())
    folders = rel.parts[:-1]
    if any(part.startswith(".") for part in folders):
        return True
    for excluded in exclude_folders:
        excluded_parts = Path(excluded.strip("/")).parts
        if folders[:len(excluded_parts)] == excluded_parts:
            return True
    return False


def doc_pages(folder, exclude_folders=(), suffixes=(".md", ".mdx")):
    """Every docs page in the docs folder, leaving out excluded folders."""
    folder = Path(folder)
    return [
        page for page in sorted(folder.rglob("*"))
        if page.suffix in suffixes and page.is_file() and not is_excluded(page, folder, exclude_folders)
    ]
