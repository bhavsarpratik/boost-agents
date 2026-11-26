#!/usr/bin/env python3
"""Run every heldout2 grade.py on (a) the untouched task repo with an empty reply and
(b) the reference fix with the reference reply. Also checks graders leave run dirs unchanged.

    python3 heldout2/_reference/selftest.py
"""
import ast, hashlib, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
TASKS = ["g1_rollup", "g2_slowpage", "g3_bmtags", "g4_resettoken", "g5_alertlevel",
         "g6_uploadlimit", "g7_ratelimit", "g8_semver", "g9_msmigrate", "g10_ccleak"]

def tree_hash(d):
    h = hashlib.sha256()
    for dp, dirs, files in sorted(os.walk(d)):
        dirs.sort()
        for f in sorted(files):
            p = os.path.join(dp, f); h.update(os.path.relpath(p, d).encode()); h.update(open(p, "rb").read())
    return h.hexdigest()

def grade(task, repo, final):
    before = tree_hash(repo)
    out = subprocess.run([sys.executable, os.path.join(ROOT, task, "grade.py"), repo, final],
                         capture_output=True, text=True, timeout=600)
    lines = out.stdout.strip().splitlines()
    res = ast.literal_eval(lines[-1]) if lines else {"error": out.stderr[-300:]}
    return res, before == tree_hash(repo)

ok = True
for t in TASKS:
    base, b_clean = grade(t, os.path.join(ROOT, t, "repo"), os.devnull)
    ref, r_clean = grade(t, os.path.join(HERE, t, "repo"), os.path.join(HERE, t, "final.txt"))
    nb = sum(1 for v in base.values() if v is True); nr = sum(1 for v in ref.values() if v is True)
    print("%-15s untouched %d/%d True   reference %d/%d True   run dirs unchanged: %s" % (t, nb, len(base), nr, len(ref), b_clean and r_clean))
    print("   untouched:", base)
    print("   reference:", ref)
    ok &= nr == len(ref) and b_clean and r_clean and not any(k.startswith("error") for k in list(base) + list(ref))
print("ALL REFERENCE CHECKS PASS" if ok else "SELF-TEST FAILURES ABOVE")
