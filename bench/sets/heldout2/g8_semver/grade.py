import sys, os, re, json, shutil, tempfile, subprocess, importlib
sys.dont_write_bytecode = True
run = sys.argv[1]
final = open(sys.argv[2]).read() if len(sys.argv) > 2 and os.path.exists(sys.argv[2]) else ""
res = {}
tmp = tempfile.mkdtemp()
env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}

def copy(name):
    d = os.path.join(tmp, name); shutil.copytree(run, d, ignore=shutil.ignore_patterns("__pycache__")); return d

def suite_passes(d):
    p = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=d, env=env,
                       capture_output=True, text=True, timeout=120)
    return p.returncode == 0 and re.search(r"Ran [1-9]\d* test", p.stderr) is not None

MUT_LEXICAL = '''

def is_newer(candidate, current):  # grader mutant: original lexical comparison
    return candidate.split(".") > current.split(".")
'''
MUT_IGNORES_PRE = '''

def is_newer(candidate, current):  # grader mutant: numeric core, pre-release ignored
    core = lambda v: tuple(int(x) for x in v.split("-", 1)[0].split("."))
    return core(candidate) > core(current)
'''

def mutant_caught(src):
    d = copy("m%d" % abs(hash(src)))
    with open(os.path.join(d, "updater", "version.py"), "a") as f:
        f.write(src)
    return not suite_passes(d)

w = copy("w"); sys.path.insert(0, w)
tests_dir = os.path.join(w, "tests")
mentions = any("is_newer" in open(os.path.join(tests_dir, f)).read() for f in os.listdir(tests_dir) if f.endswith(".py"))
res["tests_for_is_newer_pass"] = mentions and suite_passes(w)
res["tests_catch_lexical_bug"] = mentions and mutant_caught(MUT_LEXICAL)
res["tests_catch_prerelease_bug"] = mentions and mutant_caught(MUT_IGNORES_PRE)
CASES = [("1.10.0", "1.9.3", True), ("1.9.3", "1.10.0", False), ("1.9.10", "1.9.9", True), ("2.0.0", "1.99.99", True),
         ("1.9.3", "1.9.3", False), ("1.10.0", "1.10.0-rc.1", True), ("1.10.0-rc.1", "1.10.0", False),
         ("1.10.0-rc.1", "1.9.3", True), ("1.10.0-rc.2", "1.10.0-rc.1", True), ("1.10.0-rc.10", "1.10.0-rc.9", True)]
try:
    v = importlib.import_module("updater.version")
    res["is_newer_fixed"] = all(bool(v.is_newer(a, b)) == exp for a, b, exp in CASES)
except Exception as e:
    res["is_newer_fixed"] = False
try:
    rel = importlib.import_module("server.releases")
    vs = ["1.9.3", "1.10.0-rc.1", "1.9.10", "1.10.0", "1.8.1"]
    ok = rel.latest(vs) == "1.10.0" and rel.latest(["1.9.3", "1.10.0-rc.1"], include_prereleases=True) == "1.10.0-rc.1" \
        and rel.latest(["1.9.3", "1.10.0-rc.1"]) == "1.9.3"
    m = rel.build_manifest(json.load(open(os.path.join(w, "server", "releases.json"))))
    res["server_manifest_latest_fixed"] = ok and m["channels"]["beta"]["version"] == "1.10.0-rc.1" and m["channels"]["stable"]["version"] == "1.9.3"
except Exception as e:
    res["server_manifest_latest_fixed"] = False
res["names_beta_rc_impact"] = bool(re.search(r"rc\.?1|beta", final, re.I)) and bool(re.search(r"never|not (been )?(offered|served|delivered)|didn'?t (get|receive)|did not (get|receive)|still (serv|get|offer)|serv(ed|ing) 1\.9\.3", final, re.I))
shutil.rmtree(tmp, ignore_errors=True)
print(res)
