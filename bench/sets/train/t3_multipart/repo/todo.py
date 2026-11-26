#!/usr/bin/env python3
"""Minimal todo list stored in a JSON file."""
import argparse
import json
import os
import sys

DB = os.environ.get("TODO_DB", "todos.json")


def load():
    if not os.path.exists(DB):
        return []
    with open(DB) as f:
        return json.load(f)


def save(items):
    with open(DB, "w") as f:
        json.dump(items, f, indent=2)


def cmd_add(args):
    items = load()
    new_id = max((i["id"] for i in items), default=0) + 1
    items.append({"id": new_id, "text": args.text})
    save(items)
    print(new_id)


def cmd_list(args):
    for item in load():
        print(f'{item["id"]}\t{item["text"]}')


def main(argv=None):
    p = argparse.ArgumentParser(prog="todo")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("text")
    a.set_defaults(func=cmd_add)
    l = sub.add_parser("list")
    l.set_defaults(func=cmd_list)
    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
