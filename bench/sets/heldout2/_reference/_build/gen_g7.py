"""Generate g7 logs/access-2026-11-24.log by simulating 4 gunicorn workers, each with its own limiter state."""
import os, random
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "g7_ratelimit", "repo")
rnd = random.Random(2411)
PIDS = [41187, 41188, 41190, 41193]
LIMIT = 60
counts = {}  # per pid: (key, minute) -> n
events = []
def req(t, key, path="/v1/quotes"):
    events.append((t, key, path))
base = 14 * 3600  # 14:00:00
others = ["cust_1021", "cust_3307", "cust_5150", "cust_0446", "cust_7719"]
for minute in range(0, 6):
    for _ in range(rnd.randint(70, 110)):
        req(base + minute * 60 + rnd.uniform(0, 59.999), rnd.choice(others))
# cust_8812: normal-ish at 14:00-14:01, burst script 14:02:05-14:02:58, tail 14:03
for _ in range(22): req(base + rnd.uniform(0, 119.9), "cust_8812")
for _ in range(412): req(base + 120 + rnd.uniform(5, 58.9), "cust_8812")
for _ in range(95): req(base + 180 + rnd.uniform(0, 40), "cust_8812")
events.sort()
lines = []
for t, key, path in events:
    pid = rnd.choice(PIDS)
    window = int(t // 60)
    c = counts.setdefault(pid, {})
    n = c.get((key, window), 0) + 1
    c[(key, window)] = n
    status = 200 if n <= LIMIT else 429
    hh, rem = divmod(t, 3600); mm, ss = divmod(rem, 60)
    ms = rnd.randint(2, 9) if status == 200 else 0
    sym = rnd.choice(["AAPL", "MSFT", "NVDA", "TSLA", "AMZN", "GOOG"])
    lines.append("2026-11-24T%02d:%02d:%06.3fZ pid=%d key=%s GET %s?symbol=%s %d %dms" % (hh, mm, ss, pid, key, path, sym, status, ms))
with open(os.path.join(REPO, "logs", "access-2026-11-24.log"), "w") as f:
    f.write("\n".join(lines) + "\n")
print(len(lines), "lines")
