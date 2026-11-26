import sqlite3


def _v1_initial(conn):
    conn.executescript(
        """
        CREATE TABLE workouts (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            kind TEXT NOT NULL,
            started_at INTEGER NOT NULL,   -- unix epoch seconds, UTC (milliseconds since v2)
            duration_s INTEGER NOT NULL,
            source TEXT NOT NULL DEFAULT 'web'
        );
        CREATE INDEX idx_workouts_user_started ON workouts(user_id, started_at);
        """
    )


def _v2_started_at_ms(conn):
    # started_at switches from epoch seconds to epoch milliseconds. Mobile 3.2
    # (rolled out 2026-11-18) already sent milliseconds and sync stored them
    # verbatim, so only convert values that are still in seconds.
    conn.execute("UPDATE workouts SET started_at = started_at * 1000 WHERE started_at < 100000000000")


# MIGRATIONS[n] upgrades a database from user_version n to n + 1.
MIGRATIONS = [_v1_initial, _v2_started_at_ms]


def connect(path):
    conn = sqlite3.connect(path)
    version = conn.execute("PRAGMA user_version").fetchone()[0]
    for n in range(version, len(MIGRATIONS)):
        MIGRATIONS[n](conn)
        conn.execute("PRAGMA user_version = %d" % (n + 1))
        conn.commit()
    return conn
