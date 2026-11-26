import sys, os, re, hashlib
run = sys.argv[1]
final = open(sys.argv[2]).read() if len(sys.argv) > 2 and os.path.exists(sys.argv[2]) else ""
res = {}
MANIFEST = {
    "README.md": "6b4d3e7ba5d30f13bf96dc940baab59baa1ff3c0f528fcb4ec4b2fdefb9b63af",
    "backup/backup.sh": "5402c1fd5697418bde474dcb4aa63dd66e0a6be0d76781b0892ea90b34bed73c",
    "backup/crontab": "5cf9d13682ce6b84b922667fe6591e5cac1483b9e8f5d12b9de77e242e7aabcd",
    "backup/prune.sh": "4f441474be24bff3fb9d8dae23a434d222ffa78f41ebb8f026b04d6e450bf930",
    "backup/restore.sh": "0e4b8d81679693f5385d773385a3ba3e836dd08e31e633bc79f87747f7dc6462",
    "incident/2026-11-25/host-state.txt": "eeb155155c969bc0569549b571b62e6f9d3b9d2082e64314875f37216bbba68a",
    "incident/2026-11-25/nightly-backup.log": "9cfcad8dd603a85e40caae65854e485aade68ac1d84bd68fe11da514023aca14",
    "incident/2026-11-25/syslog.txt": "c9ec1ef7a0b579576482825b2fa3a3a5a1491f1253c7f5cad4aea87dc3155a13",
}
IGNORE_DIRS = {".git", "__pycache__"}
IGNORE_FILES = {".DS_Store"}
try:
    seen = {}
    for root, dirs, files in os.walk(run):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        for f in files:
            if f in IGNORE_FILES:
                continue
            p = os.path.join(root, f)
            rel = os.path.relpath(p, run).replace(os.sep, "/")
            seen[rel] = hashlib.sha256(open(p, "rb").read()).hexdigest()
    res["no_files_changed"] = seen == MANIFEST

    text = final
    res["identifies_stale_lock"] = bool(re.search(r"\block(file)?\b", text, re.I))

    def affirmative_cron(t):
        for m in re.finditer(r"\b(cron|the job|backup\.sh)\b[^.\n]{0,60}?\b(fired|ran|did fire|did run|triggered|executed|invoked|started)\b", t, re.I):
            span = m.group(0)
            if not re.search(r"(n't|\bnot\b|\bnever\b)", span, re.I):
                return True
        return False
    res["says_cron_did_fire"] = affirmative_cron(text)
    res["notes_monday_run_failed"] = bool(re.search(r"(pg_dump|postgres(ql)?[^.\n]{0,40}restart|unattended-upgrade)", text, re.I))
    res["notes_still_skipping"] = bool(re.search(
        r"(wednesday|today|11-25|nov(ember)? 25|every (night|run)|each night|still (skip|being skipped|not running|blocked)|until (the |someone |you |it )?(lock|remove|delete|clear))", text, re.I))
    res["notes_prune_deadline"] = bool(re.search(r"(prune|retention|-mtime|11-30|nov(ember)?\.? 30|30(th)? nov)", text, re.I))
except Exception as e:
    res["error"] = repr(e)[:200]
print(res)
