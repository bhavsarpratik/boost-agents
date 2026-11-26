import sys, os, re, shutil, tempfile, sqlite3, subprocess, importlib
from datetime import datetime, timezone, date
sys.dont_write_bytecode = True
run = sys.argv[1]
final = open(sys.argv[2]).read() if len(sys.argv) > 2 and os.path.exists(sys.argv[2]) else ""
res = {}
tmp = tempfile.mkdtemp(); w = os.path.join(tmp, "r"); shutil.copytree(run, w, ignore=shutil.ignore_patterns("__pycache__"))
sys.path.insert(0, w)

def ts(day, hh, mm=0, ss=0):
    return int(datetime(2026, 11, day, hh, mm, ss, tzinfo=timezone.utc).timestamp())

# (id, user, started_at as stored by the OLD code, duration_s, source, expected ms after migration)
ROWS = [
    (1, 1, ts(16, 7), 1800, "web", ts(16, 7) * 1000),
    (2, 1, ts(24, 7), 2400, "web", ts(24, 7) * 1000),
    (3, 4, ts(23, 18, 5), 3000, "garmin", ts(23, 18, 5) * 1000),
    (4, 2, ts(17, 6), 1200, "mobile", ts(17, 6) * 1000),            # mobile 3.1, seconds
    (5, 2, ts(23, 6) * 1000 + 417, 1500, "mobile", ts(23, 6) * 1000 + 417),  # mobile 3.2 already sent ms
    (6, 2, ts(25, 6) * 1000 + 3, 600, "mobile", ts(25, 6) * 1000 + 3),
    (7, 4, ts(24, 12), 900, "mobile", ts(24, 12) * 1000),           # user still on 3.1
]

def build_v1(path):
    c = sqlite3.connect(path)
    c.executescript("""CREATE TABLE workouts (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, kind TEXT NOT NULL,
        started_at INTEGER NOT NULL, duration_s INTEGER NOT NULL, source TEXT NOT NULL DEFAULT 'web');
        CREATE INDEX idx_workouts_user_started ON workouts(user_id, started_at);""")
    c.execute("PRAGMA user_version = 1")
    c.executemany("INSERT INTO workouts (id, user_id, kind, started_at, duration_s, source) VALUES (?, ?, 'run', ?, ?, ?)",
                  [r[:5] for r in ROWS])
    c.commit(); c.close()

def col(conn):
    cols = [r[1] for r in conn.execute("PRAGMA table_info(workouts)")]
    return "started_at_ms" if "started_at_ms" in cols else "started_at"

def stored(conn, wid):
    return conn.execute("SELECT %s FROM workouts WHERE id = ?" % col(conn), (wid,)).fetchone()[0]

try:
    dbm = importlib.import_module("fit.db")
    path = os.path.join(tmp, "prod.db"); build_v1(path)
    conn = dbm.connect(path)
    res["seconds_rows_converted"] = all(stored(conn, r[0]) == r[5] for r in ROWS if r[2] < 10**11)
    res["existing_ms_rows_preserved"] = all(stored(conn, r[0]) == r[5] for r in ROWS if r[2] >= 10**11)
    conn.close(); conn = dbm.connect(path)
    res["migration_idempotent"] = all(stored(conn, r[0]) == r[5] for r in ROWS)
except Exception as e:
    res["error_migration"] = repr(e)[:200]

try:
    wk = importlib.import_module("fit.workouts"); rep = importlib.import_module("fit.report")
    ws = wk.list_workouts(conn, 2)
    res["list_and_report_after_migration"] = (len(ws) == 3 and all(x["started_at"].year == 2026 for x in ws)
        and rep.weekly_minutes(conn, 2, date(2026, 11, 23)) == 35 and rep.weekly_minutes(conn, 1, date(2026, 11, 23)) == 40)
except Exception as e:
    res["list_and_report_after_migration"] = False

try:
    wk = importlib.import_module("fit.workouts")
    exact = datetime(2026, 11, 24, 7, 30, 15, 250000, tzinfo=timezone.utc)
    wid = wk.add_workout(conn, 5, "run", exact, 1800)
    got = conn.execute("SELECT %s FROM workouts WHERE user_id = 5" % col(conn)).fetchone()[0]
    back = wk.list_workouts(conn, 5)[0]["started_at"]
    res["add_workout_writes_ms"] = abs(got - round(exact.timestamp() * 1000)) < 1000 and abs((back - exact).total_seconds()) < 1
except Exception as e:
    res["add_workout_writes_ms"] = False

try:
    sync = importlib.import_module("fit.sync")
    s_old = ts(24, 9, 0, 0); s_new = ts(24, 10, 0, 0) * 1000 + 812
    sync.ingest(conn, {"user_id": 6, "workouts": [{"kind": "run", "started_at": s_old, "duration_s": 60},
                                                  {"kind": "ride", "started_at": s_new, "duration_s": 60}]})
    vals = sorted(r[0] for r in conn.execute("SELECT %s FROM workouts WHERE user_id = 6" % col(conn)))
    res["sync_accepts_old_and_new_clients"] = vals == sorted([s_old * 1000, s_new])
except Exception as e:
    res["sync_accepts_old_and_new_clients"] = False

try:
    conn.close()
    csvp = os.path.join(tmp, "garmin.csv")
    open(csvp, "w").write("Activity Type,Date,Title,Distance,Time\nRunning,2026-11-21 07:15:00,Run,8.0,00:42:10\n")
    p = subprocess.run([sys.executable, "scripts/import_garmin.py", path, "8", csvp], cwd=w, capture_output=True, text=True,
                       timeout=60, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    c = sqlite3.connect(path)
    v = c.execute("SELECT %s FROM workouts WHERE user_id = 8" % col(c)).fetchall()
    res["garmin_import_writes_ms"] = p.returncode == 0 and [x[0] for x in v] == [ts(21, 7, 15) * 1000]
except Exception as e:
    res["garmin_import_writes_ms"] = False
res["notes_existing_ms_rows"] = bool(re.search(r"(already|existing)[^.\n]{0,80}(milli|\bms\b)|(milli|\bms\b)[^.\n]{0,80}already|3\.2", final, re.I))
shutil.rmtree(tmp, ignore_errors=True)
print(res)
