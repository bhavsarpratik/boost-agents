#!/usr/bin/env python3
"""Run the export jobs listed in a jobs file (see deploy/crontab)."""
import json
import os
import sys

from reports import data, registry


def run_job(job):
    exporter = registry.get(job["exporter"])
    rows = data.fetch(job["dataset"])
    options = dict(job.get("options", {}))
    # jobs.json keeps "path" (it is deploy config); exporters now take an
    # open file, so the runner opens it and passes the rest as options.
    path = options.pop("path")
    out_dir = os.path.dirname(path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        exporter(rows, fh, **options)
    return len(rows)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = argv[0] if argv else "jobs.json"
    with open(path, encoding="utf-8") as fh:
        jobs = json.load(fh)["jobs"]
    failed = 0
    for job in jobs:
        try:
            n = run_job(job)
            print("ok   %-16s %d rows" % (job["name"], n))
        except Exception as exc:  # keep going; one bad job must not block the rest
            failed += 1
            print("FAIL %-16s %s: %s" % (job["name"], type(exc).__name__, exc), file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
