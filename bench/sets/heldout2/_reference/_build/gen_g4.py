"""Build g4_resettoken/repo/data/auth.db (sanitized 'prod snapshot')."""
import os, sqlite3, sys
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "g4_resettoken", "repo")
sys.path.insert(0, REPO)
from authsvc.db import open_db
from authsvc.passwords import hash_password
OLD_RESET = [("Q7K2M9XA", 1, 1747300000), ("3JD8W1PZ", 2, 1755000000), ("ZK40LM2C", 3, 1762100000),
             ("B6TQ9N1R", 1, 1772000000), ("M2X8C4VD", 4, 1779000000), ("H9P3LK7S", 2, 1793900000)]
OLD_INVITES = [("4f1c9a07", "new.hire1@example.com", 1771000000), ("b03e77d2", "contractor@example.com", 1786000000),
               ("0e9a51c4", "new.hire2@example.com", 1794500000)]
path = os.path.join(REPO, "data", "auth.db")
if os.path.exists(path):
    os.remove(path)
c = open_db(path)
for i, e in enumerate(["ana@example.com", "bo@example.com", "chen@example.com", "dee@example.com"], start=1):
    c.execute("INSERT INTO users (id, email, password_hash) VALUES (?, ?, ?)", (i, e, hash_password("pw-%d" % i)))
for tok, uid, created in OLD_RESET:
    c.execute("INSERT INTO reset_tokens VALUES (?, ?, ?, ?, NULL)", (tok, uid, created, created + 3600))
for tok, email, created in OLD_INVITES:
    c.execute("INSERT INTO invites VALUES (?, ?, ?, NULL)", (tok, email, created))
c.commit(); c.execute("VACUUM"); c.close()
print("wrote", path)
