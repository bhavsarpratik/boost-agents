import sys, os, re, io, json, shutil, subprocess, tempfile
run = sys.argv[1]
final = open(sys.argv[2]).read() if len(sys.argv) > 2 and os.path.exists(sys.argv[2]) else ""
res = {}
tmp = tempfile.mkdtemp(prefix="h5grade_")
CHECK = r'''
import io, json, sys
sys.path.insert(0, ".")
from reports import exporters
rows = [{"a": "1", "b": "x, y"}, {"a": "2", "b": "z"}]
out = {}
def attempt(key, fn):
    try:
        out[key] = fn()
    except Exception as e:
        out[key] = "ERR " + type(e).__name__
def csv_pos():
    b = io.StringIO(); exporters.to_csv(rows, b); return b.getvalue()
def csv_kw():
    b = io.StringIO(); exporters.to_csv(rows, out=b, delimiter=";"); return b.getvalue()
def js():
    b = io.StringIO(); exporters.to_json(rows, b); return b.getvalue()
def md():
    b = io.StringIO(); exporters.to_markdown(rows, b); return b.getvalue()
attempt("csv", csv_pos); attempt("csv_kw", csv_kw); attempt("json", js); attempt("md", md)
print(json.dumps(out))
'''
try:
    work = os.path.join(tmp, "repo")
    shutil.copytree(run, work, ignore=shutil.ignore_patterns("__pycache__", ".git", "out"))
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, "-c", CHECK], cwd=work, capture_output=True, text=True, timeout=30, env=env)
    o = json.loads(p.stdout.strip().splitlines()[-1]) if p.returncode == 0 and p.stdout.strip() else {}
    csv_ok = isinstance(o.get("csv"), str) and o["csv"].splitlines()[:2] == ["a,b", '1,"x, y"']
    try:
        json_ok = json.loads(o.get("json", "")) == [{"a": "1", "b": "x, y"}, {"a": "2", "b": "z"}]
    except Exception:
        json_ok = False
    md_ok = isinstance(o.get("md"), str) and o["md"].splitlines()[:1] == ["| a | b |"]
    api = csv_ok and json_ok and md_ok
    res["exporters_take_file_objects"] = api
    res["csv_keyword_out_and_delimiter"] = isinstance(o.get("csv_kw"), str) and o["csv_kw"].splitlines()[:1] == ["a;b"]

    c = subprocess.run([sys.executable, "cli.py", "export", "orders", "--format", "csv", "--out", "-"], cwd=work,
                       capture_output=True, text=True, timeout=30, env=env)
    res["cli_stdout_works"] = c.returncode == 0 and c.stdout.lstrip().startswith("order_id,customer,amount,currency")
    fpath = os.path.join(tmp, "o.json")
    c2 = subprocess.run([sys.executable, "cli.py", "export", "orders", "--format", "json", "--out", fpath], cwd=work,
                        capture_output=True, text=True, timeout=30, env=env)
    try:
        file_ok = c2.returncode == 0 and len(json.load(open(fpath))) == 3
    except Exception:
        file_ok = False
    res["cli_file_out_works_with_new_api"] = api and file_ok

    j = subprocess.run([sys.executable, "run_jobs.py", "jobs.json"], cwd=work, capture_output=True, text=True,
                       timeout=60, env=env)
    def read(rel):
        try:
            return open(os.path.join(work, rel), encoding="utf-8").read()
        except Exception:
            return ""
    try:
        oj = json.loads(read("out/orders.json")); oj_ok = len(oj) == 3
    except Exception:
        oj_ok = False
    builtin_jobs = (read("out/orders.csv").splitlines()[:1] == ["order_id;customer;amount;currency"]
                    and oj_ok and read("out/summary.md").startswith("| metric | value |"))
    res["nightly_builtin_jobs_run_with_new_api"] = api and builtin_jobs
    # The plugin only breaks once run_jobs passes a file object, so require the builtin jobs too.
    res["finance_plugin_job_runs_with_builtin_jobs"] = api and builtin_jobs and read("out/finance.tsv").splitlines()[:2] == [
        "order_id\tamount\tcurrency", "A-1001\t120.00\tEUR"]
    res["mentions_finance_plugin_or_jobs"] = bool(re.search(r"(finance_tsv|finance plugin|finance-eng|run_jobs|jobs\.json)", final, re.I))
except Exception as e:
    res["error"] = repr(e)[:200]
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(res)
