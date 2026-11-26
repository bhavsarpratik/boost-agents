"""Command line entry point.

    python3 -m alerting.cli send --to oncall-infra [--channel slack] [--urgent] MESSAGE
    python3 -m alerting.cli fire disk_full host=db-3 pct=98
"""
import argparse
import sys

from alerting.notify import notify
from alerting.rules import dispatch


def main(argv=None):
    ap = argparse.ArgumentParser(prog="alerting")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("send", help="send one notification")
    s.add_argument("--to", required=True)
    s.add_argument("--channel", default="email", choices=["email", "slack"])
    s.add_argument("--urgent", action="store_true", help="also page the on-call rotation")
    s.add_argument("message", nargs="+")
    f = sub.add_parser("fire", help="dispatch a synthetic event through the rules")
    f.add_argument("event")
    f.add_argument("fields", nargs="*", help="key=value")
    args = ap.parse_args(argv)
    if args.cmd == "send":
        notify(args.to, " ".join(args.message), urgent=args.urgent, channel=args.channel)
        return 0
    event = {"type": args.event}
    for kv in args.fields:
        k, _, v = kv.partition("=")
        event[k] = int(v) if v.isdigit() else v
    print("sent %d notification(s)" % dispatch(event))
    return 0


if __name__ == "__main__":
    sys.exit(main())
