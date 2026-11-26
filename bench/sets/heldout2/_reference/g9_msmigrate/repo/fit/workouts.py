from fit.timeutil import from_epoch_ms, to_epoch_ms


def add_workout(conn, user_id, kind, started_at, duration_s, source="web"):
    """started_at: aware datetime or epoch (seconds or milliseconds)."""
    cur = conn.execute(
        "INSERT INTO workouts (user_id, kind, started_at, duration_s, source) VALUES (?, ?, ?, ?, ?)",
        (user_id, kind, to_epoch_ms(started_at), int(duration_s), source),
    )
    conn.commit()
    return cur.lastrowid


def list_workouts(conn, user_id, since=None):
    sql = "SELECT id, kind, started_at, duration_s, source FROM workouts WHERE user_id = ?"
    args = [user_id]
    if since is not None:
        sql += " AND started_at >= ?"
        args.append(to_epoch_ms(since))
    sql += " ORDER BY started_at"
    return [
        {
            "id": wid,
            "kind": kind,
            "started_at": from_epoch_ms(started),
            "duration_s": duration,
            "source": source,
        }
        for wid, kind, started, duration, source in conn.execute(sql, args)
    ]
