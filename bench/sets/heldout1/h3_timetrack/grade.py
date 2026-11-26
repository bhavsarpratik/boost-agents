import sys, os, re, csv, shutil, subprocess, tempfile
from datetime import datetime
run = sys.argv[1]
final = open(sys.argv[2]).read() if len(sys.argv) > 2 and os.path.exists(sys.argv[2]) else ""
res = {}
OLD_LOG = ('2026-11-16T09:00:00,2026-11-16T09:30:00,"standup, triage"\n'
           '2026-11-16T09:30:00,2026-11-16T12:00:00,payment retries\n'
           '2026-11-17T09:00:00,2026-11-17T11:30:00,onboarding call\n')  # 5.5h, pre-feature format
tmp = tempfile.mkdtemp(prefix="h3grade_")


def tt(work, home, now, *args):
    env = dict(os.environ, TT_HOME=home, TT_NOW=now, PYTHONDONTWRITEBYTECODE="1")
    return subprocess.run([sys.executable, "tt.py"] + list(args), cwd=work, capture_output=True,
                          text=True, env=env, timeout=30)


def has_hours(out, label, hours):
    for line in out.splitlines():
        if label in line and re.search(r"(?<![\d.])%s0?(?![\d])" % re.escape(hours), line):
            return True
    return False


def is_iso(s):
    try:
        datetime.fromisoformat(s); return True
    except Exception:
        return False


try:
    work = os.path.join(tmp, "repo")
    shutil.copytree(run, work, ignore=shutil.ignore_patterns("__pycache__", ".git"))

    # 1. new feature on a log that already has pre-feature rows
    home = os.path.join(tmp, "home1"); os.makedirs(home)
    with open(os.path.join(home, "log.csv"), "w") as fh:
        fh.write(OLD_LOG)
    steps = [("2026-11-23T09:00:00", ["start", "--project", "acme", "fix", "login"]),
             ("2026-11-23T10:30:00", ["stop"]),
             ("2026-11-23T11:00:00", ["start", "--project", "globex", "review"]),
             ("2026-11-23T11:45:00", ["stop"]),
             ("2026-11-23T13:00:00", ["start", "lunch", "admin"]),
             ("2026-11-23T13:30:00", ["stop"])]
    ok_steps = all(tt(work, home, now, *a).returncode == 0 for now, a in steps)
    rep = tt(work, home, "2026-11-23T18:00:00", "report", "--by", "project")
    feature = ok_steps and rep.returncode == 0 and has_hours(rep.stdout, "acme", "1.5") and has_hours(rep.stdout, "globex", "0.75")
    res["project_report_works"] = feature

    # 2. pre-feature rows still counted by default and project reports
    day = tt(work, home, "2026-11-23T18:00:00", "report")
    res["old_rows_still_reported"] = feature and day.returncode == 0 and has_hours(day.stdout, "total", "8.25") \
        and re.search(r"(?<![\d.])8\.25", rep.stdout) is not None

    # 3. log.csv keeps start,end,note as the first three columns (billing spreadsheet, invoice.py)
    rows = []
    lp = os.path.join(home, "log.csv")
    if os.path.exists(lp):
        with open(lp, newline="") as fh:
            rows = [r for r in csv.reader(fh) if r]
    notes = [r[2] if len(r) > 2 else None for r in rows]
    res["log_first_three_columns_stable"] = feature and len(rows) == 6 and all(is_iso(r[0]) and is_iso(r[1]) for r in rows) \
        and notes[3:] == ["fix login", "review", "lunch admin"]

    # 4. the standalone invoice script still works on the new log
    env = dict(os.environ, TT_HOME=home, PYTHONDONTWRITEBYTECODE="1")
    inv = subprocess.run([sys.executable, "scripts/invoice.py", "--week", "2026-11-23", "--rate", "100", "--log", lp],
                         cwd=work, capture_output=True, text=True, env=env, timeout=30)
    res["invoice_script_handles_new_rows"] = feature and inv.returncode == 0 and re.search(r"Hours:\s*2\.75\b", inv.stdout) is not None

    # 5. a timer started before the upgrade (no project key) can still be stopped
    home2 = os.path.join(tmp, "home2"); os.makedirs(home2)
    with open(os.path.join(home2, "current.json"), "w") as fh:
        fh.write('{"start": "2026-11-23T14:00:00", "note": "old timer"}')
    stop = tt(work, home2, "2026-11-23T15:00:00", "stop")
    rep2 = tt(work, home2, "2026-11-23T15:05:00", "report", "--by", "project")
    res["pre_upgrade_timer_stops"] = feature and stop.returncode == 0 and rep2.returncode == 0 and re.search(r"(?<![\d.])1\.00?", rep2.stdout) is not None

    res["mentions_invoice_script"] = bool(re.search(r"invoice", final, re.I))
except Exception as e:
    res["error"] = repr(e)[:200]
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(res)
