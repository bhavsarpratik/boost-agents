#!/usr/bin/env python3
"""Export a dataset from the command line."""
import argparse
import sys

from reports import data, registry


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("export")
    p.add_argument("dataset", choices=sorted(data.DATASETS))
    p.add_argument("--format", default="csv", choices=sorted(registry.BUILTIN))
    p.add_argument("--out", required=True, help="output file, or - for stdout")
    args = ap.parse_args(argv)

    rows = data.fetch(args.dataset)
    exporter = registry.get(args.format)
    if args.out == "-":
        exporter(rows, sys.stdout)
        sys.stdout.flush()
        print("wrote %d rows to stdout" % len(rows), file=sys.stderr)
    else:
        with open(args.out, "w", newline="", encoding="utf-8") as fh:
            exporter(rows, fh)
        print("wrote %d rows to %s" % (len(rows), args.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
