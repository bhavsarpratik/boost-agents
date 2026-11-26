"""Plain-text summaries of log entries."""
from collections import defaultdict


def _render(totals, label_width):
    lines = []
    grand = 0.0
    for key in sorted(totals):
        lines.append("%-*s %7.2fh" % (label_width, key, totals[key]))
        grand += totals[key]
    lines.append("%-*s %7.2fh" % (label_width, "total", grand))
    return "\n".join(lines)


def by_day(entries):
    totals = defaultdict(float)
    for e in entries:
        totals[e.start.date().isoformat()] += e.hours
    return _render(totals, 10)


def by_project(entries):
    totals = defaultdict(float)
    for e in entries:
        totals[getattr(e, "project", "") or "(none)"] += e.hours
    width = max([len(k) for k in totals] + [5])
    return _render(totals, width)


def by_note(entries):
    totals = defaultdict(float)
    for e in entries:
        totals[e.note or "(no note)"] += e.hours
    width = max([len(k) for k in totals] + [5])
    return _render(totals, width)
