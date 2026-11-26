"""On-disk storage: log.csv (finished entries) and current.json (running timer)."""
import csv
import json
import os
from collections import namedtuple
from datetime import datetime


def home():
    return os.environ.get("TT_HOME") or os.path.expanduser("~/.tt")


def now():
    override = os.environ.get("TT_NOW")
    if override:
        return datetime.fromisoformat(override)
    return datetime.now().replace(microsecond=0)


def log_path():
    return os.path.join(home(), "log.csv")


def current_path():
    return os.path.join(home(), "current.json")


class Entry(namedtuple("Entry", "start end note")):
    __slots__ = ()

    @property
    def hours(self):
        return (self.end - self.start).total_seconds() / 3600.0


def read_entries():
    path = log_path()
    if not os.path.exists(path):
        return []
    entries = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.reader(fh):
            if not row:
                continue
            start, end, note = row
            entries.append(Entry(datetime.fromisoformat(start), datetime.fromisoformat(end), note))
    return entries


def append_entry(entry):
    os.makedirs(home(), exist_ok=True)
    with open(log_path(), "a", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerow([entry.start.isoformat(), entry.end.isoformat(), entry.note])


def read_current():
    try:
        with open(current_path(), encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return None


def write_current(data):
    os.makedirs(home(), exist_ok=True)
    tmp = current_path() + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh)
    os.replace(tmp, current_path())


def clear_current():
    try:
        os.remove(current_path())
    except FileNotFoundError:
        pass
