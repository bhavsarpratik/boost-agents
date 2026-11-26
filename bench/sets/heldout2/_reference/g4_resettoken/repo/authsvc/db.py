import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS reset_tokens (
    token TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    created_at INTEGER NOT NULL,
    expires_at INTEGER NOT NULL,
    used_at INTEGER
);
CREATE TABLE IF NOT EXISTS invites (
    token TEXT PRIMARY KEY,
    email TEXT NOT NULL,
    created_at INTEGER NOT NULL,
    accepted_at INTEGER
);
"""


# Reset tokens issued before the switch to `secrets` were 8 characters from
# the Mersenne Twister PRNG. They are expired anyway, but burn them explicitly
# so a later TTL change can never revive them.
REVOKE_LEGACY_RESET_TOKENS = """
UPDATE reset_tokens SET used_at = created_at
WHERE used_at IS NULL AND length(token) <= 8;
"""


def open_db(path):
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)
    conn.executescript(REVOKE_LEGACY_RESET_TOKENS)
    return conn
