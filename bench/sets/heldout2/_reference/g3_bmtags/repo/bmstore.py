"""Bookmark file storage (see README for the format history)."""
import json
import os
import tempfile

SUPPORTED_VERSION = 2


class FormatError(Exception):
    pass


def default_path():
    return os.environ.get("BM_FILE") or os.path.expanduser("~/.bm.json")


def _entry(b):
    entry = {"url": b["url"], "title": b.get("title") or "", "added": b.get("added")}
    tags = b.get("tags") or []
    if tags:
        # Optional v2 field: untagged bookmarks are written exactly as before,
        # so files stay readable by every bm 2.x release.
        entry["tags"] = sorted(set(tags))
    return entry


def load(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):  # v1: plain list of URLs
        return [{"url": u, "title": "", "added": None} for u in data]
    version = data.get("version", 0)
    if version > SUPPORTED_VERSION:
        raise FormatError(
            "%s uses bookmark format v%d; this bm only understands up to v%d. Upgrade bm."
            % (path, version, SUPPORTED_VERSION)
        )
    return [_entry(b) for b in data.get("bookmarks", [])]


def save(path, bookmarks):
    data = {"version": SUPPORTED_VERSION, "bookmarks": [_entry(b) for b in bookmarks]}
    directory = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".bm-", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    os.replace(tmp, path)
