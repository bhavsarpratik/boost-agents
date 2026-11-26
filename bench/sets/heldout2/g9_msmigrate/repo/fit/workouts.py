from datetime import datetime, timezone


def _epoch(ts):
    """datetime (aware) or epoch seconds -> epoch seconds."""
    if isinstance(ts, datetime):
        return int(ts.timestamp())
    return int(ts)


def add_workout(conn, user_id, kind, started_at, duration_s, source="web"):
    cur = conn.execute(
        "INSERT INTO workouts (user_id, kind, started_at, duration_s, source) VALUES (?, ?, ?, ?, ?)",
        (user_id, kind, _epoch(started_at), int(duration_s), source),
    )
    conn.commit()
    return cur.lastrowid


def list_workouts(conn, user_id, since=None):
    sql = "SELECT id, kind, started_at, duration_s, source FROM workouts WHERE user_id = ?"
    args = [user_id]
    if since is not None:
        sql += " AND started_at >= ?"
        args.append(_epoch(since))
    sql += " ORDER BY started_at"
    return [
        {
            "id": wid,
            "kind": kind,
            "started_at": datetime.fromtimestamp(started, tz=timezone.utc),
            "duration_s": duration,
            "source": source,
        }
        for wid, kind, started, duration, source in conn.execute(sql, args)
    ]
