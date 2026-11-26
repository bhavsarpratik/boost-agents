import os
import sqlite3
import tempfile
import unittest

from fit.db import connect


class MigrationTest(unittest.TestCase):
    def test_v1_to_v2(self):
        path = os.path.join(tempfile.mkdtemp(), "v1.db")
        c = sqlite3.connect(path)
        c.executescript("CREATE TABLE workouts (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, kind TEXT NOT NULL,"
                        " started_at INTEGER NOT NULL, duration_s INTEGER NOT NULL, source TEXT NOT NULL DEFAULT 'web');")
        c.execute("PRAGMA user_version = 1")
        c.execute("INSERT INTO workouts VALUES (1, 1, 'run', 1795500000, 60, 'web')")
        c.execute("INSERT INTO workouts VALUES (2, 2, 'run', 1795500000123, 60, 'mobile')")  # mobile 3.2 row
        c.commit(); c.close()
        for _ in range(2):  # second connect must not convert again
            conn = connect(path)
            rows = dict(conn.execute("SELECT id, started_at FROM workouts"))
            self.assertEqual(rows, {1: 1795500000000, 2: 1795500000123})
            conn.close()


if __name__ == "__main__":
    unittest.main()
