#!/usr/bin/env python3
"""Drop expired sessions from the store. Cron: */10 * * * *."""
import argparse
import json
import os
import sys
import time

# Sessions idle longer than this are deleted.
MAX_IDLE_SECONDS = 30 * 60


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--store", default=os.environ.get("APP_SESSION_STORE", "var/sessions.json"))
    args = ap.parse_args(argv)
    try:
        with open(args.store, encoding="utf-8") as fh:
            store = json.load(fh)
    except FileNotFoundError:
        return 0
    now = time.time()
    kept = {sid: rec for sid, rec in store.items() if now - rec["last_seen"] <= MAX_IDLE_SECONDS}
    tmp = args.store + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(kept, fh)
    os.replace(tmp, args.store)
    print("purged %d of %d sessions" % (len(store) - len(kept), len(store)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
