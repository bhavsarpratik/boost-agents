import sys, os, re, csv, shutil, tempfile, subprocess
run = sys.argv[1]
final = open(sys.argv[2]).read() if len(sys.argv) > 2 and os.path.exists(sys.argv[2]) else ""
res = {}
tmp = tempfile.mkdtemp(); w = os.path.join(tmp, "r"); shutil.copytree(run, w, ignore=shutil.ignore_patterns("__pycache__"))
env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
CUST = [("1042", "Acme Corp", "WEST"), ("2210", "Cobalt Labs", "EAST"), ("315", "Dune Outfitters", "SOUTH"),
        ("R-77", "Granite Resellers", "SOUTH"), ("5120", "Fathom Media", "NORTH")]
OLD = [("1042", 10000), ("2210", 2000), ("315", 300)]
NEW = [("00001042", 50000), ("00002210", 4000), ("00000315", 700), ("R-77", 900), ("00005120", 60)]

def write(name, header, rows):
    p = os.path.join(tmp, name)
    with open(p, "w", newline="") as f:
        c = csv.writer(f); c.writerow(header); c.writerows(rows)
    return p

cust = write("customers.csv", ["customer_id", "name", "region"], CUST)
old = write("orders_2026-11-20.csv", ["order_id", "customer_id", "amount_cents", "placed_at"],
            [("SO-%d" % i, c, a, "2026-11-20 10:00:00") for i, (c, a) in enumerate(OLD)])
new = write("orders_2026-11-23.csv", ["order_id", "customer_id", "amount_cents", "placed_at"],
            [("LG-%06d" % i, c, a, "2026-11-23T10:00:00Z") for i, (c, a) in enumerate(NEW)])

def rollup(files, label):
    out = os.path.join(tmp, "out_" + label)
    p = subprocess.run([sys.executable, "run_rollup.py", *files, "--customers", cust, "--out", out, "--label", label],
                       cwd=w, env=env, capture_output=True, text=True, timeout=60)
    if p.returncode != 0:
        return None
    rows = list(csv.reader(open(os.path.join(out, "rollup_%s.csv" % label))))[1:]
    return {"region": {k: v for s, k, v in rows if s == "region"}, "top": [(k, v) for s, k, v in rows if s == "top_account"]}

try:
    r = rollup([new], "new")
    res["regional_padded_ids_ok"] = bool(r) and r["region"] == {"WEST": "500.00", "EAST": "40.00", "SOUTH": "16.00", "NORTH": "0.60"}
    res["top_accounts_padded_ids_ok"] = bool(r) and r["top"][:2] == [("Acme Corp", "500.00"), ("Cobalt Labs", "40.00")] and all(k != "UNKNOWN" for k, _ in r["top"])
    res["alnum_ids_still_match"] = bool(r) and ("Granite Resellers", "9.00") in r["top"]
    m = rollup([old, new], "wk")
    res["weekly_mixed_formats_merge"] = bool(m) and m["top"][:1] == [("Acme Corp", "600.00")] and m["region"].get("WEST") == "600.00" and "UNKNOWN" not in m["region"]
except Exception as e:
    res["error"] = repr(e)[:200]

def no_unknown(day):
    p = os.path.join(run, "out", "rollup_%s.csv" % day)
    if not os.path.exists(p):
        return False
    rows = list(csv.reader(open(p)))[1:]
    return bool(rows) and all(k != "UNKNOWN" for _, k, _ in rows) and any(s == "region" for s, _, _ in rows)
res["sent_reports_regenerated"] = no_unknown("2026-11-23") and no_unknown("2026-11-24")
res["identifies_zero_padding"] = bool(re.search(r"zero[- ]?pad|leading zeros?|padded|zfill|left[- ]pad", final, re.I))
shutil.rmtree(tmp, ignore_errors=True)
print(res)
