#!/usr/bin/env python3
"""bm - tiny bookmark manager."""
import argparse
import datetime
import html
import sys

import bmstore

__version__ = "2.4.0"


def cmd_add(args, bookmarks):
    if any(b["url"] == args.url for b in bookmarks):
        print("already bookmarked: %s" % args.url, file=sys.stderr)
        return 1
    entry = {
        "url": args.url,
        "title": args.title or "",
        "added": datetime.date.today().isoformat(),
    }
    if args.tag:
        entry["tags"] = sorted(set(args.tag))
    bookmarks.append(entry)
    bmstore.save(args.file, bookmarks)
    return 0


def cmd_list(args, bookmarks):
    wanted = set(args.tag or [])
    for b in bookmarks:
        if wanted and not wanted.issubset(b.get("tags") or []):
            continue
        print("%s\t%s" % (b["url"], b["title"]))
    return 0


def cmd_rm(args, bookmarks):
    keep = [b for b in bookmarks if b["url"] not in args.urls]
    if len(keep) == len(bookmarks):
        print("not found", file=sys.stderr)
        return 1
    bmstore.save(args.file, keep)
    return 0


def cmd_export(args, bookmarks):
    print("<!DOCTYPE NETSCAPE-Bookmark-file-1>")
    print('<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">')
    print("<TITLE>Bookmarks</TITLE><H1>Bookmarks</H1><DL><p>")
    for b in bookmarks:
        tags = b.get("tags") or []
        attr = ' TAGS="%s"' % html.escape(",".join(tags)) if tags else ""
        print('  <DT><A HREF="%s"%s>%s</A>' % (html.escape(b["url"]), attr, html.escape(b["title"] or b["url"])))
    print("</DL><p>")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="bm", description=__doc__)
    ap.add_argument("--file", default=None, help="bookmarks file (default: $BM_FILE or ~/.bm.json)")
    ap.add_argument("--version", action="version", version="bm " + __version__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add"); p.add_argument("url"); p.add_argument("--title")
    p.add_argument("--tag", action="append", help="tag the bookmark (repeatable)")
    p.set_defaults(fn=cmd_add)
    p = sub.add_parser("list")
    p.add_argument("--tag", action="append", help="only bookmarks with this tag (repeatable: all must match)")
    p.set_defaults(fn=cmd_list)
    p = sub.add_parser("rm"); p.add_argument("urls", nargs="+"); p.set_defaults(fn=cmd_rm)
    p = sub.add_parser("export"); p.set_defaults(fn=cmd_export)
    args = ap.parse_args(argv)
    args.file = args.file or bmstore.default_path()
    try:
        bookmarks = bmstore.load(args.file)
    except bmstore.FormatError as e:
        print("bm: %s" % e, file=sys.stderr)
        return 2
    return args.fn(args, bookmarks)


if __name__ == "__main__":
    sys.exit(main())
