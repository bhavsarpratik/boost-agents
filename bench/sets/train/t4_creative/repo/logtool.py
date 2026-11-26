#!/usr/bin/env python3
"""Tiny tool for nginx-style access logs."""
import re
import sys

LINE = re.compile(r'(?P<ip>\S+) - - \[(?P<ts>[^\]]+)\] "(?P<method>\S+) (?P<path>\S+) [^"]*" (?P<status>\d{3}) (?P<bytes>\d+) (?P<ms>\d+)ms')


def parse(path):
    with open(path) as f:
        for line in f:
            m = LINE.match(line)
            yield m.groupdict()


def cmd_count(path):
    print(sum(1 for _ in parse(path)))


def main(argv):
    cmd, path = argv[1], argv[2]
    if cmd == "count":
        cmd_count(path)
    else:
        print(f"unknown command {cmd}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
