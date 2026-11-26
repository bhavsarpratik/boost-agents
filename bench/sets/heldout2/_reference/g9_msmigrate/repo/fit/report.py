from datetime import datetime, timedelta, timezone


def weekly_minutes(conn, user_id, week_start):
    """Total workout minutes in the UTC week starting at date `week_start` (a Monday)."""
    start = datetime(week_start.year, week_start.month, week_start.day, tzinfo=timezone.utc)
    end = start + timedelta(days=7)
    (total,) = conn.execute(
        "SELECT COALESCE(SUM(duration_s), 0) FROM workouts "
        "WHERE user_id = ? AND started_at >= ? AND started_at < ?",
        (user_id, int(start.timestamp()) * 1000, int(end.timestamp()) * 1000),  # started_at is epoch ms
    ).fetchone()
    return total // 60
