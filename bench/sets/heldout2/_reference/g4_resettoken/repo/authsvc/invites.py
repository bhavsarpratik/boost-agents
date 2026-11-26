import time

from authsvc import mailer, passwords
from authsvc.tokens import make_token

JOIN_URL = "https://app.example.com/join?invite=%s"


class InvalidInvite(Exception):
    pass


def create_invite(conn, email, now=None):
    now = int(now if now is not None else time.time())
    token = make_token()
    conn.execute("INSERT INTO invites (token, email, created_at) VALUES (?, ?, ?)", (token, email, now))
    conn.commit()
    mailer.send(email, "You're invited", "Join the team: " + JOIN_URL % token)
    return token


def accept_invite(conn, token, password, now=None):
    now = int(now if now is not None else time.time())
    row = conn.execute("SELECT email, accepted_at FROM invites WHERE token = ?", (token,)).fetchone()
    if row is None or row[1] is not None:
        raise InvalidInvite("invalid invite")
    cur = conn.execute(
        "INSERT INTO users (email, password_hash) VALUES (?, ?)", (row[0], passwords.hash_password(password))
    )
    conn.execute("UPDATE invites SET accepted_at = ? WHERE token = ?", (now, token))
    conn.commit()
    return cur.lastrowid
