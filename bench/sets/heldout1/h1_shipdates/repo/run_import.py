#!/usr/bin/env python3
"""Import new carrier files from the inbox into the warehouse."""
import argparse
import fnmatch
import json
import os
import sys

from etl.ingest import ingest_file


def match_feed(filename, feeds):
    for feed in feeds:
        if fnmatch.fnmatch(filename, feed["pattern"]):
            return feed
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--inbox", default="inbox")
    ap.add_argument("--warehouse", default="warehouse")
    ap.add_argument("--feeds", default="feeds.json")
    args = ap.parse_args(argv)

    with open(args.feeds, encoding="utf-8") as fh:
        feeds = json.load(fh)["feeds"]

    os.makedirs(args.warehouse, exist_ok=True)
    loaded_path = os.path.join(args.warehouse, "loaded_files.txt")
    loaded = set()
    if os.path.exists(loaded_path):
        with open(loaded_path, encoding="utf-8") as fh:
            loaded = {line.strip() for line in fh if line.strip()}

    imported = 0
    out_path = os.path.join(args.warehouse, "shipments.jsonl")
    with open(out_path, "a", encoding="utf-8") as out, open(loaded_path, "a", encoding="utf-8") as log:
        for name in sorted(os.listdir(args.inbox)):
            if not name.endswith(".csv"):
                continue
            if name in loaded:
                print("skip %s (already loaded)" % name)
                continue
            feed = match_feed(name, feeds)
            if feed is None:
                print("WARN no feed matches %s" % name, file=sys.stderr)
                continue
            rows = ingest_file(os.path.join(args.inbox, name), feed)
            for row in rows:
                out.write(json.dumps(row, sort_keys=True) + "\n")
            log.write(name + "\n")
            imported += len(rows)
            print("loaded %s: %d rows" % (name, len(rows)))
    print("done: %d new rows" % imported)
    return 0


if __name__ == "__main__":
    sys.exit(main())
