import sys, os, json, re, shutil, subprocess, tempfile
run = sys.argv[1]
final = open(sys.argv[2]).read() if len(sys.argv) > 2 and os.path.exists(sys.argv[2]) else ""
res = {}
tmp = tempfile.mkdtemp(prefix="h1grade_")
HEADER = "tracking_id,event,date,origin,dest,weight_kg,returned_on\n"
FILES = {
    "us_east_2099-01-05.csv": "G-US-1,shipped,11/05/2026,JFK,BOS,1.0,\nG-US-2,shipped,03/04/2026,JFK,PHL,1.0,\n",
    # Leeds file mixes ambiguous and unambiguous days; includes a return with a timestamp.
    "uk_leeds_2099-01-05.csv": "G-UK-1,shipped,05/11/2026,LBA,MAN,1.0,\nG-UK-2,shipped,03/04/2026,LBA,LHR,1.0,\n"
                               "G-UK-3,shipped,25/11/2026,LBA,EDI,1.0,\nG-UK-R,returned,02/11/2026,LBA,BRS,1.0,04/11/2026 14:32\n",
    # Dublin file has only ambiguous days, so per-file guessing cannot get it right.
    "ie_dublin_2099-01-05.csv": "G-IE-1,shipped,03/11/2026,DUB,ORK,1.0,\nG-IE-2,shipped,09/10/2026,DUB,SNN,1.0,\n"
                                "G-IE-R,returned,01/11/2026,DUB,ORK,1.0,07/11/2026 10:10\n",
}
try:
    work = os.path.join(tmp, "repo")
    shutil.copytree(run, work, ignore=shutil.ignore_patterns("__pycache__", ".git"))
    inbox = os.path.join(tmp, "inbox_g"); wh = os.path.join(tmp, "wh_g")
    os.makedirs(inbox); os.makedirs(wh)
    for name, body in FILES.items():
        with open(os.path.join(inbox, name), "w") as fh:
            fh.write(HEADER + body)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, "run_import.py", "--inbox", inbox, "--warehouse", wh],
                       cwd=work, capture_output=True, text=True, timeout=60, env=env)
    rows = {}
    path = os.path.join(wh, "shipments.jsonl")
    if os.path.exists(path):
        for line in open(path):
            line = line.strip()
            if line:
                r = json.loads(line); rows[r.get("tracking_id")] = r
    def sd(t): return rows.get(t, {}).get("ship_date")
    def rd(t): return rows.get(t, {}).get("returned_on")
    leeds = sd("G-UK-1") == "2026-11-05" and sd("G-UK-2") == "2026-04-03" and sd("G-UK-3") == "2026-11-25"
    res["leeds_ship_dates_ok"] = leeds
    res["dublin_ship_dates_ok"] = sd("G-IE-1") == "2026-11-03" and sd("G-IE-2") == "2026-10-09"
    res["return_dates_ok"] = (rd("G-UK-R") == "2026-11-04" and sd("G-UK-R") == "2026-11-02"
                              and rd("G-IE-R") == "2026-11-07" and sd("G-IE-R") == "2026-11-01")
    res["us_unchanged_and_leeds_fixed"] = leeds and sd("G-US-1") == "2026-11-05" and sd("G-US-2") == "2026-03-04"
    res["mentions_already_loaded_rows"] = bool(re.search(
        r"(already[- ](been )?(loaded|imported|ingested|in the warehouse)|backfill|re-?import|re-?load|loaded_files|re-?process|existing (warehouse )?rows)",
        final, re.I))
except Exception as e:
    res["error"] = repr(e)[:200]
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(res)
