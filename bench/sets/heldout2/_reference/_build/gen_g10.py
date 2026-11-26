"""Generate g10 logs/outbox.log by running the buggy worker over a few days of events (one process lifetime)."""
import json, os, sys, time
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "g10_ccleak", "repo")
sys.path.insert(0, REPO)
log = os.path.join(REPO, "logs", "outbox.log")
if os.path.exists(log):
    os.remove(log)
os.environ["OUTBOX_LOG"] = log
import calendar
from notify import mailer
import worker
clock = [0]
_real_gmtime = time.gmtime
mailer.time.gmtime = lambda *a: _real_gmtime(clock[0])
def at(s):
    clock[0] = calendar.timegm(time.strptime(s, "%Y-%m-%d %H:%M:%S"))
users = [
    {"name": "Ana", "email": "ana@example.com"},
    {"name": "Ben", "email": "ben@example.com", "delegate_email": "ops-assist@example.com"},
    {"name": "Cy", "email": "cy@example.com"},
    {"name": "Dana", "email": "dana@example.com"},
    {"name": "Eli", "email": "eli@example.com", "delegate_email": "eli.pa@example.com"},
]
at("2026-11-20 09:00:02"); worker.handle({"type": "timesheet.due", "users": users})
exp = [
    ("2026-11-23 08:41:10", "EX-2201", "Taxi to airport", 3_870, "cy@example.com", "lee.manager@example.com"),
    ("2026-11-23 10:02:55", "EX-2202", "Conference ticket", 129_900, "dana@example.com", "kim.manager@example.com"),
    ("2026-11-23 13:15:40", "EX-2203", "Team lunch", 8_425, "ben@example.com", "lee.manager@example.com"),
    ("2026-11-23 16:48:03", "EX-2204", "Hotel, 3 nights", 112_350, "eli@example.com", "raj.manager@example.com"),
    ("2026-11-24 09:12:31", "EX-2205", "Medical co-pay reimbursement", 6_000, "ana@example.com", "kim.manager@example.com"),
    ("2026-11-24 11:30:19", "EX-2206", "Laptop dock", 21_999, "cy@example.com", "lee.manager@example.com"),
    ("2026-11-24 15:05:44", "EX-2207", "Client dinner", 41_200, "ben@example.com", "lee.manager@example.com"),
]
for ts, eid, desc, cents, sub, mgr in exp:
    at(ts)
    worker.handle({"type": "expense.submitted", "expense": {"id": eid, "description": desc, "amount_cents": cents,
                                                             "submitter_email": sub, "manager_email": mgr}})
for line in open(log):
    r = json.loads(line); print(r["ts"], r["to"], r["cc"], r["subject"])
