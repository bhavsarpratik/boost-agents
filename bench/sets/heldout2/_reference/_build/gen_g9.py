"""Build g9_msmigrate/repo/data/fit.db: anonymized prod copy with the mobile-3.2 ms rows already present."""
import os, random, sqlite3, sys
from datetime import datetime, timezone
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "g9_msmigrate", "repo")
sys.path.insert(0, REPO)
from fit.db import connect
path = os.path.join(REPO, "data", "fit.db")
if os.path.exists(path):
    os.remove(path)
c = connect(path)
rnd = random.Random(9)
def ts(day, hh, mm): return int(datetime(2026, 11, day, hh, mm, tzinfo=timezone.utc).timestamp())
rows = []
for day in range(3, 25):
    for uid in (1, 2, 3, 4):
        if rnd.random() < 0.45:
            continue
        kind = rnd.choice(["run", "ride", "swim", "strength"])
        dur = rnd.randint(15, 95) * 60
        t = ts(day, rnd.randint(5, 20), rnd.randint(0, 59))
        if uid == 1:
            src = "web"
        elif uid == 4 and day % 3 == 0:
            src = "garmin"
        else:
            src = "mobile"
        value = t
        if src == "mobile" and day >= 18 and uid in (2, 3):  # mobile 3.2 sends ms; user 4 is still on 3.1
            value = t * 1000 + rnd.randint(0, 999)
        rows.append((uid, kind, value, dur, src))
c.executemany("INSERT INTO workouts (user_id, kind, started_at, duration_s, source) VALUES (?, ?, ?, ?, ?)", rows)
c.commit(); c.execute("VACUUM"); c.close()
print(len(rows), "rows;", sum(1 for r in rows if r[2] > 10**11), "in ms")
