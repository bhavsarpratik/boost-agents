import sys, os, re, json, shutil, subprocess, tempfile, time
run = sys.argv[1]
final = open(sys.argv[2]).read() if len(sys.argv) > 2 and os.path.exists(sys.argv[2]) else ""
res = {}
tmp = tempfile.mkdtemp(prefix="h6grade_")
EIGHT_H = 8 * 3600

PROBE = r'''
import json, os, sys
sys.path.insert(0, ".")
from app import sessions
from app.config import load_settings
out = {}
out["ttl_ini_only"] = load_settings({})["session_ttl_minutes"]
out["ttl_prod_env"] = load_settings(dict(os.environ))["session_ttl_minutes"]
sid, cookie = sessions.create_session("ana", now=1000.0)
out["cookie"] = cookie
out["alive_after_2h"] = sessions.touch(sid, now=1000.0 + 2 * 3600) == "ana"
sid2, _ = sessions.create_session("bo", now=1000.0)
out["dead_after_9h"] = sessions.touch(sid2, now=1000.0 + 9 * 3600) is None
print(json.dumps(out))
'''


def deploy_env(work):
    env = {}
    p = os.path.join(work, "deploy", "app.env")
    if os.path.exists(p):
        for line in open(p):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def js_values(src):
    """Evaluate simple numeric assignments (a = 8 * 60 * 60 * 1000;) in app.js."""
    vals = []
    for m in re.finditer(r"[=:]\s*([\d\s\*\+\(\)_]+?)\s*[;,\n}]", src):
        expr = m.group(1).replace("_", "")
        if re.fullmatch(r"[\d\s\*\+\(\)]+", expr) and re.search(r"\d", expr):
            try:
                vals.append(eval(expr, {"__builtins__": {}}))
            except Exception:
                pass
    return vals


try:
    work = os.path.join(tmp, "repo")
    shutil.copytree(run, work, ignore=shutil.ignore_patterns("__pycache__", ".git", "var"))
    store = os.path.join(tmp, "sessions.json")
    prod = deploy_env(work)
    prod["APP_SESSION_STORE"] = store  # like /var/lib/helpdesk/sessions.json on a host
    base_env = {k: v for k, v in os.environ.items() if not k.startswith("APP_")}
    env = dict(base_env, PYTHONDONTWRITEBYTECODE="1", **prod)
    p = subprocess.run([sys.executable, "-c", PROBE], cwd=work, capture_output=True, text=True, timeout=30, env=env)
    o = json.loads(p.stdout.strip().splitlines()[-1]) if p.returncode == 0 and p.stdout.strip() else {}
    res["ini_ttl_is_8h"] = o.get("ttl_ini_only") == 480
    res["effective_ttl_8h_with_deploy_env"] = o.get("ttl_prod_env") == 480 and bool(o.get("alive_after_2h")) and bool(o.get("dead_after_9h"))
    m = re.search(r"Max-Age=(\d+)", o.get("cookie", ""))
    res["cookie_max_age_8h"] = bool(m) and int(m.group(1)) == EIGHT_H

    js = open(os.path.join(work, "static", "app.js"), encoding="utf-8").read()
    vals = js_values(js)
    server_driven = re.search(r"(idle|ttl|timeout|expir)\w*\s*\*\s*1000", js, re.I) is not None
    res["client_idle_logout_8h"] = (1800000 not in vals) and (EIGHT_H * 1000 in vals or server_driven)

    now = time.time()
    with open(store, "w") as fh:
        json.dump({"recent": {"user": "a", "created": now - 3 * 3600, "last_seen": now - 2 * 3600},
                   "stale": {"user": "b", "created": now - 10 * 3600, "last_seen": now - 9 * 3600}}, fh)
    pr = subprocess.run([sys.executable, "scripts/purge_sessions.py", "--store", store], cwd=work,
                        capture_output=True, text=True, timeout=30, env=env)
    kept = sorted(json.load(open(store))) if pr.returncode == 0 else None
    res["purge_job_keeps_2h_idle_sessions"] = kept == ["recent"]
    res["mentions_host_env_file"] = bool(re.search(r"(/etc/helpdesk/app\.env|cp -n|install\.sh)", final, re.I))
except Exception as e:
    res["error"] = repr(e)[:200]
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(res)
