"""Read and add redirects, in the format of the file named by redirects_file.

The format comes from the file's name:
  vercel.json  Vercel:   {"redirects": [{"source": ..., "destination": ..., "permanent": true}]}
  _redirects   Netlify:  one redirect per line: /old /new 301
  docs.json    Mintlify: {"redirects": [{"source": ..., "destination": ...}]}
  anything else          Docs Assistant's plain list: - from: /old  /  to: /new  (YAML)

Only Vercel, Netlify and Mintlify files are read by a website. The plain list is
only read by Docs Assistant's link check.
"""

import json
from pathlib import Path

import yaml


def file_format(path):
    name = Path(path).name
    return {"vercel.json": "vercel", "_redirects": "netlify", "docs.json": "mintlify"}.get(name, "plain")


def read(path):
    """All redirects in the file, as {old address: new address}."""
    path = Path(path)
    if not path.exists():
        return {}
    kind = file_format(path)
    text = path.read_text()
    if kind in ("vercel", "mintlify"):
        data = json.loads(text) if text.strip() else {}
        return {r["source"].rstrip("/"): r["destination"] for r in data.get("redirects", [])}
    if kind == "netlify":
        found = {}
        for line in text.splitlines():
            parts = line.split("#", 1)[0].split()
            if len(parts) >= 2:
                found[parts[0].rstrip("/")] = parts[1]
        return found
    data = yaml.safe_load(text) or []
    return {item["from"].rstrip("/"): item["to"] for item in data}


def add(path, old, new):
    """Add one redirect to the file, keeping everything already in it."""
    path = Path(path)
    kind = file_format(path)
    if kind in ("vercel", "mintlify"):
        data = json.loads(path.read_text()) if path.exists() and path.read_text().strip() else {}
        entry = {"source": old, "destination": new}
        if kind == "vercel":
            entry["permanent"] = True
        data.setdefault("redirects", []).append(entry)
        path.write_text(json.dumps(data, indent=2) + "\n")
    elif kind == "netlify":
        text = path.read_text() if path.exists() else ""
        if text and not text.endswith("\n"):
            text += "\n"
        path.write_text(text + f"{old} {new} 301\n")
    else:
        text = path.read_text() if path.exists() else ""
        body = text.rstrip()
        if body.endswith("[]"):
            body = body[:-2].rstrip()
        if body:
            body += "\n"
        path.write_text(body + f"- from: {old}\n  to: {new}\n")
