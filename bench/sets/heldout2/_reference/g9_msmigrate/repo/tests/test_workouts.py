import os
import tempfile
import unittest
from datetime import date, datetime, timezone

from fit.db import connect
from fit.report import weekly_minutes
from fit.sync import ingest
from fit.workouts import add_workout, list_workouts


class WorkoutsTest(unittest.TestCase):
    def setUp(self):
        self.conn = connect(os.path.join(tempfile.mkdtemp(), "t.db"))

    def test_add_and_list(self):
        ts = datetime(2026, 11, 24, 7, 30, tzinfo=timezone.utc)
        add_workout(self.conn, 1, "run", ts, 1800)
        [w] = list_workouts(self.conn, 1)
        self.assertEqual(w["started_at"], ts)
        self.assertEqual(w["kind"], "run")

    def test_sync(self):
        ts = int(datetime(2026, 11, 24, 6, 0, tzinfo=timezone.utc).timestamp())
        ingest(self.conn, {"user_id": 2, "workouts": [{"kind": "ride", "started_at": ts, "duration_s": 3600}]})
        self.assertEqual(list_workouts(self.conn, 2)[0]["source"], "mobile")

    def test_sync_accepts_seconds_and_ms(self):
        secs = int(datetime(2026, 11, 24, 6, 0, tzinfo=timezone.utc).timestamp())
        ingest(self.conn, {"user_id": 3, "workouts": [
            {"kind": "run", "started_at": secs, "duration_s": 60},               # mobile <= 3.1
            {"kind": "run", "started_at": secs * 1000 + 250, "duration_s": 60},  # mobile 3.2
        ]})
        stored = [r[0] for r in self.conn.execute("SELECT started_at FROM workouts WHERE user_id = 3 ORDER BY id")]
        self.assertEqual(stored, [secs * 1000, secs * 1000 + 250])

    def test_add_keeps_milliseconds(self):
        ts = datetime(2026, 11, 24, 7, 30, 15, 250000, tzinfo=timezone.utc)
        add_workout(self.conn, 1, "run", ts, 60)
        self.assertEqual(list_workouts(self.conn, 1)[0]["started_at"], ts)

    def test_weekly_minutes(self):
        add_workout(self.conn, 1, "run", datetime(2026, 11, 23, 7, 0, tzinfo=timezone.utc), 1800)
        add_workout(self.conn, 1, "run", datetime(2026, 11, 29, 23, 0, tzinfo=timezone.utc), 600)
        add_workout(self.conn, 1, "run", datetime(2026, 11, 30, 0, 0, tzinfo=timezone.utc), 600)
        self.assertEqual(weekly_minutes(self.conn, 1, date(2026, 11, 23)), 40)


if __name__ == "__main__":
    unittest.main()
