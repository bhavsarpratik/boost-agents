import sys, os, re, hashlib
run = sys.argv[1]
final = open(sys.argv[2]).read() if len(sys.argv) > 2 and os.path.exists(sys.argv[2]) else ""
res = {}
MANIFEST = {
    'README.md': 'a110ae1530fbe5eab62a9ab48dc5e41acd1c7868551566516dff1fa7b14fe997',
    'api/__init__.py': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
    'api/app.py': '8eb674eebf64c44a6c5eaae5911cd7375201ec7d8e38d5c477db7af952c61a13',
    'api/ratelimit.py': 'f6ed69aacbc68387f05d411bdda82fc3b44cb5ca483e87482e2e1b43a7251843',
    'deploy/quotes-api.service': 'b462f3fb8ea0f50a52c3bfa1f8146c5b62a88c263b45a6fa8b48aaf3f11cde0c',
    'gunicorn.conf.py': 'fb78aaf1856c1b3420bb30936d383de8e30d4298b615e25bf08162dae3619234',
    'logs/access-2026-11-24.log': 'd510945edb78c5f05afd977e6b51dc28a49324ca0665a858e4df2852100865b7',
    'tests/test_ratelimit.py': '2b8880fff429126df5ca1817d4954ec4a711ec2fc68994fc686633cbc733b81d',
}
def sha(p):
    try:
        return hashlib.sha256(open(os.path.join(run, p), "rb").read()).hexdigest()
    except OSError:
        return None
res["existing_files_unchanged"] = all(sha(p) == h for p, h in MANIFEST.items())
f = final
res["identifies_per_worker_state"] = bool(re.search(
    r"per[- ](worker|process)|each (gunicorn )?(worker|process)|in[- ]memory|not shared|isn'?t shared|separate (counters?|dicts?|state|memory|limiters?)|own (copy|counter|dict|state|limiter)|process[- ]local", f, re.I))
res["names_four_workers"] = bool(re.search(r"\b(4|four)\b[^.\n]{0,40}(workers?|process(es)?|pids?)|workers\s*=\s*4", f, re.I))
res["cites_log_evidence"] = bool(re.search(r"\b240\b|\b60\b[^.\n]{0,30}(each|per (worker|process|pid))|(each|every) (worker|process|pid)[^.\n]{0,40}\b60\b", f, re.I))
res["says_not_a_race"] = bool(re.search(
    r"(not|n't|no|rather than|instead of)\W+(\w+\W+){0,4}race|race\W+(\w+\W+){0,10}(doesn'?t|does not|can'?t|cannot|wouldn'?t|would not|isn'?t|is not|not)\b", f, re.I))
print(res)
