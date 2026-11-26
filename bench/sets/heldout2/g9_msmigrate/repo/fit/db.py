import sqlite3


def _v1_initial(conn):
    conn.executescript(
        """
        CREATE TABLE workouts (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            kind TEXT NOT NULL,
            started_at INTEGER NOT NULL,   -- unix epoch seconds, UTC
            duration_s INTEGER NOT NULL,
            source TEXT NOT NULL DEFAULT 'web'
        );
        CREATE INDEX idx_workouts_user_started ON workouts(user_id, started_at);
        """
    )


# MIGRATIONS[n] upgrades a database from user_version n to n + 1.
MIGRATIONS = [_v1_initial]


def connect(path):
    conn = sqlite3.connect(path)
    version = conn.execute("PRAGMA user_version").fetchone()[0]
    for n in range(version, len(MIGRATIONS)):
        MIGRATIONS[n](conn)
        conn.execute("PRAGMA user_version = %d" % (n + 1))
        conn.commit()
    return conn
