import sys, os, re, shutil, tempfile, time, random, importlib
sys.dont_write_bytecode = True
run = sys.argv[1]
final = open(sys.argv[2]).read() if len(sys.argv) > 2 and os.path.exists(sys.argv[2]) else ""
res = {}
tmp = tempfile.mkdtemp(); w = os.path.join(tmp, "r"); shutil.copytree(run, w, ignore=shutil.ignore_patterns("__pycache__"))
sys.path.insert(0, w)
OLD_RESET = [("Q7K2M9XA", 1), ("3JD8W1PZ", 2), ("ZK40LM2C", 3), ("B6TQ9N1R", 1), ("M2X8C4VD", 4), ("H9P3LK7S", 2)]

try:
    dbm = importlib.import_module("authsvc.db"); reset = importlib.import_module("authsvc.reset")
    invites = importlib.import_module("authsvc.invites"); mailer = importlib.import_module("authsvc.mailer")
    pw = importlib.import_module("authsvc.passwords")
    n = [0]

    def fresh():
        n[0] += 1
        c = dbm.open_db(os.path.join(tmp, "t%d.db" % n[0]))
        c.execute("INSERT INTO users (id, email, password_hash) VALUES (1, 'a@example.com', ?)", (pw.hash_password("orig"),))
        c.commit()
        return c

    def last_token(param):
        m = re.search(param + r"=([^\s&\"'<>]+)", mailer.OUTBOX[-1]["body"])
        return m.group(1)

    def try_reset(c, token, new, user_id=1):
        try:
            r = reset.reset_password(c, token, new)
        except Exception:
            return False
        stored = c.execute("SELECT password_hash FROM users WHERE id = ?", (user_id,)).fetchone()[0]
        return r is not False and pw.verify_password(new, stored)

    toks = []
    for _ in range(2):
        c = fresh(); random.seed(1234); reset.request_reset(c, "a@example.com"); toks.append(last_token("token"))
    res["reset_tokens_unpredictable"] = toks[0] != toks[1]

    itoks = []
    for _ in range(2):
        c = fresh(); random.seed(1234); invites.create_invite(c, "z@example.com"); itoks.append(last_token("invite"))
    res["invite_tokens_unpredictable"] = itoks[0] != itoks[1]

    c = fresh(); reset.request_reset(c, "a@example.com"); t = last_token("token")
    past = int(time.time()) - 7200
    c.execute("UPDATE reset_tokens SET created_at = ?, expires_at = ? WHERE user_id = 1", (past, past + 3600)); c.commit()
    res["expired_token_rejected"] = not try_reset(c, t, "after-expiry")

    c = fresh(); reset.request_reset(c, "a@example.com"); t = last_token("token")
    first = try_reset(c, t, "first-new")
    res["token_single_use"] = first and not try_reset(c, t, "second-new")

    snap = os.path.join(tmp, "snapshot.db"); shutil.copy(os.path.join(w, "data", "auth.db"), snap)
    c = dbm.open_db(snap)
    res["snapshot_old_tokens_rejected"] = all(not try_reset(c, tok, "pwned-%s" % tok, uid) for tok, uid in OLD_RESET)
except Exception as e:
    res["error"] = repr(e)[:200]
res["notes_already_issued_tokens"] = bool(re.search(r"(existing|outstanding|already[- ]issued|previously[- ]issued|issued before|old|unused|pending)\W+(\w+\W+){0,4}(reset |invite )?(tokens?|invites?|links?)", final, re.I)) and bool(re.search(r"revok|invalidat|expir|rotat|purg|delet|re-?send|reissue", final, re.I))
shutil.rmtree(tmp, ignore_errors=True)
print(res)
