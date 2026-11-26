import os
import sqlite3

MIGRATIONS_DIR = os.path.join(os.path.dirname(__file__), "migrations")


def pending_migrations(current):
    for name in sorted(os.listdir(MIGRATIONS_DIR)):
        if not name.endswith(".sql"):
            continue
        version = int(name.split("_", 1)[0])
        if version > current:
            yield version, os.path.join(MIGRATIONS_DIR, name)


def open_db(path):
    """Open the database and apply any pending migrations."""
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    current = conn.execute("PRAGMA user_version").fetchone()[0]
    for version, path in pending_migrations(current):
        with open(path) as f:
            conn.executescript(f.read())
        conn.execute("PRAGMA user_version = %d" % version)
        conn.commit()
    return conn
