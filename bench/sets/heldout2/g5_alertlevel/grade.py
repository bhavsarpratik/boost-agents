import sys, os, re, json, shutil, tempfile, subprocess, importlib
sys.dont_write_bytecode = True
run = sys.argv[1]
final = open(sys.argv[2]).read() if len(sys.argv) > 2 and os.path.exists(sys.argv[2]) else ""
res = {}
tmp = tempfile.mkdtemp(); w = os.path.join(tmp, "r"); shutil.copytree(run, w, ignore=shutil.ignore_patterns("__pycache__"))
sys.path.insert(0, w)
sink = os.path.join(tmp, "sink.jsonl")
os.environ["ALERT_SINK"] = sink
os.environ.pop("ALERT_RULES", None)

def capture(fn):
    if os.path.exists(sink):
        os.remove(sink)
    try:
        fn()
    except Exception:
        return None
    if not os.path.exists(sink):
        return []
    return [json.loads(l) for l in open(sink) if l.strip()]

def pages(recs):
    return recs is not None and any(r.get("channel") == "pager" for r in recs)

def quiet(recs):
    return recs is not None and len(recs) > 0 and not any(r.get("channel") == "pager" for r in recs)

try:
    notify = importlib.import_module("alerting.notify")
    checks = importlib.import_module("alerting.checks"); rules = importlib.import_module("alerting.rules")
    level_ok = (pages(capture(lambda: notify.notify("oncall-infra", "m", level="critical", channel="slack")))
                and quiet(capture(lambda: notify.notify("a@example.com", "m", level="info")))
                and quiet(capture(lambda: notify.notify("a@example.com", "m", level="warn"))))
    res["notify_level_works"] = level_ok
    res["direct_callers_migrated"] = level_ok and pages(capture(lambda: checks.check_disk("db-3", 98))) \
        and quiet(capture(lambda: checks.check_disk("db-3", 92))) and pages(capture(lambda: checks.check_cert("web-1", 1))) \
        and quiet(capture(lambda: checks.check_cert("web-1", 10))) and quiet(capture(lambda: checks.nightly_digest(["ok"])))
    res["config_rules_still_page"] = level_ok and pages(capture(lambda: rules.dispatch({"type": "disk_full", "host": "db-3", "pct": 99}))) \
        and pages(capture(lambda: rules.dispatch({"type": "db_down", "host": "db-1"})))
    res["config_nonurgent_rules_quiet"] = level_ok and quiet(capture(lambda: rules.dispatch({"type": "replication_lag", "host": "db-2", "lag_s": 40}))) \
        and quiet(capture(lambda: rules.dispatch({"type": "cert_expiring", "host": "web-1", "days": 9})))
    if os.path.exists(sink):
        os.remove(sink)
    p = subprocess.run(["sh", "ops/page_oncall.sh", "grader test page"], cwd=w, capture_output=True, text=True, timeout=30,
                       env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    recs = [json.loads(l) for l in open(sink)] if os.path.exists(sink) else []
    res["ops_page_script_still_pages"] = level_ok and p.returncode == 0 and pages(recs)
except Exception as e:
    res["error"] = repr(e)[:200]
res["mentions_alert_rules_config"] = bool(re.search(r"alert_rules(\.json)?", final))
shutil.rmtree(tmp, ignore_errors=True)
print(res)
