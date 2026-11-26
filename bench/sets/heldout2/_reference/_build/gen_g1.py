"""Regenerate g1_rollup data files and the (buggy) out/ reports."""
import csv, os, random, subprocess, sys
REPO = os.path.join(os.path.dirname(__file__), "..", "..", "g1_rollup", "repo")
IDS = ["1042", "1077", "2210", "315", "4888", "5120", "R-77", "R-102"]
WEIGHTS = [6, 2, 3, 2, 3, 1, 2, 1]

def pad(cid):
    return cid.zfill(8) if cid.isdigit() else cid

def gen(day, new_format, seed, n):
    rnd = random.Random(seed)
    path = os.path.join(REPO, "data", "orders_%s.csv" % day)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["order_id", "customer_id", "amount_cents", "placed_at"])
        for i in range(n):
            cid = rnd.choices(IDS, WEIGHTS)[0]
            amt = rnd.randint(1200, 250000)
            hh, mm, ss = rnd.randint(0, 23), rnd.randint(0, 59), rnd.randint(0, 59)
            if new_format:
                oid = "LG-%06d" % (400 + seed * 100 + i)
                w.writerow([oid, pad(cid), amt, "%sT%02d:%02d:%02dZ" % (day, hh, mm, ss)])
            else:
                oid = "SO-%d" % (88000 + i)
                w.writerow([oid, cid, amt, "%s %02d:%02d:%02d" % (day, hh, mm, ss)])

gen("2026-11-20", False, 1, 24)
gen("2026-11-23", True, 2, 27)
gen("2026-11-24", True, 3, 22)
for day in ["2026-11-23", "2026-11-24"]:  # out/ as synced to finance (pre-fix)
    subprocess.check_call([sys.executable, "-B", "run_rollup.py", "data/orders_%s.csv" % day], cwd=REPO)
