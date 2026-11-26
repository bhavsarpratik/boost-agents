"""Mobile sync. Body: {"user_id": 7, "workouts": [{"kind", "started_at", "duration_s", ...}]}"""


def ingest(conn, payload):
    n = 0
    for w in payload["workouts"]:
        conn.execute(
            "INSERT INTO workouts (user_id, kind, started_at, duration_s, source) VALUES (?, ?, ?, ?, 'mobile')",
            (int(payload["user_id"]), w["kind"], int(w["started_at"]), int(w["duration_s"])),
        )
        n += 1
    conn.commit()
    return n
