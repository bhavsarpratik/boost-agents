"""Build the search index structure from a docs directory."""
import os
import re

from .links import _all_slugs, resolve_links, slug_for
from .markdown import split_front_matter, title_of, to_text

WORD = re.compile(r"[a-z0-9][a-z0-9_\-]*[a-z0-9]|[a-z0-9]")
STOPWORDS = frozenset(
    "a an and are as at be by can for from has have if in into is it its of on or "
    "that the then this to was were will with you your".split()
)


def tokenize(text):
    return [t for t in WORD.findall(text.lower()) if t not in STOPWORDS]


def unique_terms(tokens):
    """Distinct terms in first-seen order."""
    # dict preserves insertion order; a list membership test here was
    # quadratic in the number of distinct terms (slow on generated API pages).
    return list(dict.fromkeys(tokens))


def doc_paths(docs_dir):
    paths = []
    for root, dirs, files in os.walk(docs_dir):
        dirs.sort()
        for name in sorted(files):
            if name.endswith(".md"):
                rel = os.path.relpath(os.path.join(root, name), docs_dir)
                paths.append(rel.replace(os.sep, "/"))
    return sorted(paths)


def build(docs_dir):
    """Return (index, warnings)."""
    docs, terms, warnings = [], {}, []
    slugs = _all_slugs(docs_dir)  # once per build, not once per link
    for doc_id, rel in enumerate(doc_paths(docs_dir)):
        with open(os.path.join(docs_dir, rel), encoding="utf-8") as fh:
            meta, body = split_front_matter(fh.read())
        tokens = tokenize(to_text(body))
        tf = {}
        for t in tokens:
            tf[t] = tf.get(t, 0) + 1
        uniq = unique_terms(tokens)
        top = sorted(uniq, key=lambda t: -tf[t])[:10]
        links, broken = resolve_links(rel, body, docs_dir, slugs)
        for target in broken:
            warnings.append("%s: broken link -> %s" % (rel, target))
        for t in uniq:
            terms.setdefault(t, []).append([doc_id, tf[t]])
        docs.append({
            "id": doc_id,
            "path": rel,
            "slug": slug_for(rel, meta),
            "title": title_of(meta, body, rel),
            "top_terms": top,
            "links": links,
        })
    return {"version": 2, "docs": docs, "terms": terms}, warnings
