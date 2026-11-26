"""Mobile sync. Body: {"user_id": 7, "workouts": [{"kind", "started_at", "duration_s", ...}]}

started_at is epoch milliseconds from mobile >= 3.2 and epoch seconds from
older clients, which are still in use; both are stored as milliseconds.
"""
from fit.timeutil import to_epoch_ms


def ingest(conn, payload):
    n = 0
    for w in payload["workouts"]:
        conn.execute(
            "INSERT INTO workouts (user_id, kind, started_at, duration_s, source) VALUES (?, ?, ?, ?, 'mobile')",
            (int(payload["user_id"]), w["kind"], to_epoch_ms(w["started_at"]), int(w["duration_s"])),
        )
        n += 1
    conn.commit()
    return n
