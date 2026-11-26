#!/usr/bin/env python3
"""Import a Garmin Connect CSV export for one user.

    python3 scripts/import_garmin.py data/fit.db USER_ID export.csv
"""
import calendar
import csv
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fit.db import connect  # noqa: E402

KINDS = {"Running": "run", "Cycling": "ride", "Pool Swim": "swim", "Strength Training": "strength"}


def main(db_path, user_id, csv_path):
    conn = connect(db_path)
    n = 0
    with open(csv_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            started = calendar.timegm(time.strptime(row["Date"], "%Y-%m-%d %H:%M:%S")) * 1000  # UTC; stored as epoch ms
            h, m, s = (int(x) for x in row["Time"].split(":"))
            conn.execute(
                "INSERT INTO workouts (user_id, kind, started_at, duration_s, source) VALUES (?, ?, ?, ?, 'garmin')",
                (int(user_id), KINDS.get(row["Activity Type"], "other"), started, h * 3600 + m * 60 + s),
            )
            n += 1
    conn.commit()
    print("imported %d workouts" % n)


if __name__ == "__main__":
    main(*sys.argv[1:4])
