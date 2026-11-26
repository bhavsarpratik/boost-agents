"""Resolve internal Markdown links to doc slugs."""
import os
import posixpath
import re

from .markdown import split_front_matter

LINK = re.compile(r"\[[^\]]*\]\(([^)#\s]+)(#[^)\s]*)?\)")


def slug_for(rel, meta):
    return meta.get("slug") or rel[:-3].replace("/", "-")


def _all_slugs(docs_dir):
    """Map every doc's relative path to its slug.

    This walks and reads the whole tree, so call it once per build and pass
    the result to resolve_links().
    """
    slugs = {}
    for root, dirs, files in os.walk(docs_dir):
        dirs.sort()
        for name in sorted(files):
            if not name.endswith(".md"):
                continue
            path = os.path.join(root, name)
            rel = os.path.relpath(path, docs_dir).replace(os.sep, "/")
            with open(path, encoding="utf-8") as fh:
                meta, _ = split_front_matter(fh.read())
            slugs[rel] = slug_for(rel, meta)
    return slugs


def resolve_links(doc_rel, body, docs_dir, slugs=None):
    """Return (slugs, broken_targets) for the internal links in ``body``.

    ``slugs`` is the path->slug map from _all_slugs(); it is computed here
    when not supplied (one tree walk per call, so builds should pass it).
    """
    resolved, broken = [], []
    for m in LINK.finditer(body):
        target = m.group(1)
        if "://" in target or target.startswith("mailto:") or not target.endswith(".md"):
            continue
        rel = posixpath.normpath(posixpath.join(posixpath.dirname(doc_rel), target))
        if slugs is None:
            slugs = _all_slugs(docs_dir)
        if rel in slugs:
            resolved.append(slugs[rel])
        else:
            broken.append(target)
    return resolved, broken
