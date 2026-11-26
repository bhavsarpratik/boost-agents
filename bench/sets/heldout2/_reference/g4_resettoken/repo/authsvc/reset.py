import time

from authsvc import mailer, passwords
from authsvc.tokens import make_token

RESET_TTL_SECONDS = 3600
RESET_URL = "https://app.example.com/reset?token=%s"


class InvalidToken(Exception):
    pass


def request_reset(conn, email, now=None):
    now = int(now if now is not None else time.time())
    row = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
    if row is None:
        return None  # do not reveal whether the account exists
    token = make_token()
    conn.execute(
        "INSERT INTO reset_tokens (token, user_id, created_at, expires_at) VALUES (?, ?, ?, ?)",
        (token, row[0], now, now + RESET_TTL_SECONDS),
    )
    conn.commit()
    mailer.send(email, "Reset your password", "Reset your password: " + RESET_URL % token)
    return token


def reset_password(conn, token, new_password, now=None):
    now = int(now if now is not None else time.time())
    row = conn.execute(
        "SELECT user_id FROM reset_tokens WHERE token = ? AND used_at IS NULL AND expires_at > ?",
        (token, now),
    ).fetchone()
    if row is None:
        raise InvalidToken("unknown, expired or already used token")
    user_id = row[0]
    # Single use: burn this token and any other outstanding ones for the user.
    conn.execute(
        "UPDATE reset_tokens SET used_at = ? WHERE user_id = ? AND used_at IS NULL", (now, user_id)
    )
    conn.execute(
        "UPDATE users SET password_hash = ? WHERE id = ?",
        (passwords.hash_password(new_password), user_id),
    )
    conn.commit()
    return user_id
