#!/usr/bin/env python3
"""tt - tiny time tracker."""
import argparse
import sys
from datetime import date, datetime

from ttlib import report, store


def cmd_start(args):
    cur = store.read_current()
    if cur:
        print("already tracking %r since %s" % (cur["note"], cur["start"]), file=sys.stderr)
        return 1
    note = " ".join(args.note)
    data = {"start": store.now().isoformat(), "note": note}
    if args.project:
        data["project"] = args.project
    store.write_current(data)
    print("started: %s%s" % (note, " [%s]" % args.project if args.project else ""))
    return 0


def cmd_stop(args):
    cur = store.read_current()
    if not cur:
        print("nothing running", file=sys.stderr)
        return 1
    # Timers started by an older version have no "project" key.
    entry = store.Entry(datetime.fromisoformat(cur["start"]), store.now(), cur.get("note", ""),
                        cur.get("project", ""))
    store.append_entry(entry)
    store.clear_current()
    print("stopped: %s (%.2fh)" % (entry.note, entry.hours))
    return 0


def cmd_status(args):
    cur = store.read_current()
    if not cur:
        print("idle")
        return 0
    elapsed = store.now() - datetime.fromisoformat(cur["start"])
    print("tracking %r for %s" % (cur["note"], elapsed))
    return 0


def cmd_report(args):
    entries = store.read_entries()
    if args.date_from:
        entries = [e for e in entries if e.start.date() >= args.date_from]
    if args.date_to:
        entries = [e for e in entries if e.start.date() <= args.date_to]
    if args.by == "note":
        print(report.by_note(entries))
    elif args.by == "project":
        print(report.by_project(entries))
    else:
        print(report.by_day(entries))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="tt", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("start", help="start a timer")
    p.add_argument("note", nargs="*")
    p.add_argument("--project", "-p", help="client/project to bill the time to")
    p.set_defaults(func=cmd_start)

    p = sub.add_parser("stop", help="stop the running timer")
    p.set_defaults(func=cmd_stop)

    p = sub.add_parser("status", help="show the running timer")
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("report", help="summarise logged hours")
    p.add_argument("--by", choices=["day", "note", "project"], default="day")
    p.add_argument("--from", dest="date_from", type=date.fromisoformat)
    p.add_argument("--to", dest="date_to", type=date.fromisoformat)
    p.set_defaults(func=cmd_report)

    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
