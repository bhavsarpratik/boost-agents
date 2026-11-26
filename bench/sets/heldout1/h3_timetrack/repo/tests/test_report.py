import os
import shutil
import tempfile
import unittest
from datetime import datetime

from ttlib import report, store

SAMPLE = os.path.join(os.path.dirname(__file__), "..", "sample", "log.csv")


class ReportTest(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.home)
        shutil.copy(SAMPLE, os.path.join(self.home, "log.csv"))
        os.environ["TT_HOME"] = self.home
        self.addCleanup(os.environ.pop, "TT_HOME", None)

    def test_by_day_total(self):
        out = report.by_day(store.read_entries())
        self.assertIn("2026-11-16", out)
        self.assertTrue(out.splitlines()[-1].endswith("12.75h"))

    def test_by_note(self):
        out = report.by_note(store.read_entries())
        self.assertIn("payment retries", out)
        self.assertIn("7.25h", out)


if __name__ == "__main__":
    unittest.main()
