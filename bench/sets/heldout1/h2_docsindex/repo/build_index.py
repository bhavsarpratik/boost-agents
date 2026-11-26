#!/usr/bin/env python3
"""Build the docs site search index."""
import argparse
import json
import os
import sys

from docsindex.indexer import build


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("docs_dir", nargs="?", default="docs")
    ap.add_argument("-o", "--out", default="site/search-index.json")
    args = ap.parse_args(argv)

    index, warnings = build(args.docs_dir)
    for w in warnings:
        print("WARN " + w, file=sys.stderr)
    out_dir = os.path.dirname(args.out)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(index, fh, sort_keys=True, separators=(",", ":"))
    print("indexed %d docs, %d terms -> %s" % (len(index["docs"]), len(index["terms"]), args.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
