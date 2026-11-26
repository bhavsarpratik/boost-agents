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
    p.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    rows = data.fetch(args.dataset)
    registry.get(args.format)(rows, args.out)
    print("wrote %d rows to %s" % (len(rows), args.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
