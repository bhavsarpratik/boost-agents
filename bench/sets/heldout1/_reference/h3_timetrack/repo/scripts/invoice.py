#!/usr/bin/env python3
"""Friday invoice summary from log.csv.

Standalone on purpose: it runs on the billing laptop against the synced copy
of log.csv, where ttlib is not installed.
"""
import argparse
import csv
import os
import sys
from datetime import datetime, timedelta


def main(argv=None):
    default_log = os.path.join(os.environ.get("TT_HOME") or os.path.expanduser("~/.tt"), "log.csv")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--week", required=True, help="Monday of the week, YYYY-MM-DD")
    ap.add_argument("--rate", type=float, default=95.0, help="hourly rate")
    ap.add_argument("--log", default=default_log)
    args = ap.parse_args(argv)

    monday = datetime.strptime(args.week, "%Y-%m-%d")
    week_end = monday + timedelta(days=7)
    hours = 0.0
    with open(args.log, newline="", encoding="utf-8") as fh:
        for row in csv.reader(fh):
            if not row:
                continue
            # Columns 1-3 are start,end,note; tt >= 0.5.0 may append a project.
            s, e = datetime.fromisoformat(row[0]), datetime.fromisoformat(row[1])
            if monday <= s < week_end:
                hours += (e - s).total_seconds() / 3600.0
    print("Week of %s" % args.week)
    print("Hours:  %.2f" % hours)
    print("Amount: %.2f" % (hours * args.rate))
    return 0


if __name__ == "__main__":
    sys.exit(main())
