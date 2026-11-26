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


if __name__ == "__main__":
    unittest.main()
