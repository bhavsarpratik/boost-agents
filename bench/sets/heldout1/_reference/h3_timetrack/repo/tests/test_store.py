import os
import shutil
import tempfile
import unittest
from datetime import datetime

from ttlib import store


class StoreTest(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.home)
        os.environ["TT_HOME"] = self.home
        self.addCleanup(os.environ.pop, "TT_HOME", None)

    def test_round_trip_with_comma_in_note(self):
        e = store.Entry(datetime(2026, 11, 16, 9), datetime(2026, 11, 16, 9, 30), "standup, triage")
        store.append_entry(e)
        self.assertEqual(store.read_entries(), [e])

    def test_current_timer(self):
        self.assertIsNone(store.read_current())
        store.write_current({"start": "2026-11-16T09:00:00", "note": "x"})
        self.assertEqual(store.read_current()["note"], "x")
        store.clear_current()
        self.assertIsNone(store.read_current())

    def test_old_three_column_rows_and_new_project_rows(self):
        with open(os.path.join(self.home, "log.csv"), "w") as fh:
            fh.write('2026-11-16T09:00:00,2026-11-16T09:30:00,"standup, triage"\n')
        store.append_entry(store.Entry(datetime(2026, 11, 17, 9), datetime(2026, 11, 17, 10), "x", "acme"))
        old, new = store.read_entries()
        self.assertEqual(old.project, "")
        self.assertEqual(new.project, "acme")
        with open(os.path.join(self.home, "log.csv")) as fh:
            self.assertTrue(fh.read().splitlines()[1].startswith("2026-11-17T09:00:00,2026-11-17T10:00:00,x,acme"))


if __name__ == "__main__":
    unittest.main()
