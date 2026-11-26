import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")


def tt(home, now, *args):
    env = dict(os.environ, TT_HOME=home, TT_NOW=now, PYTHONDONTWRITEBYTECODE="1")
    return subprocess.run([sys.executable, os.path.join(ROOT, "tt.py")] + list(args),
                          capture_output=True, text=True, env=env)


class CliTest(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.home)

    def test_project_report_and_invoice(self):
        tt(self.home, "2026-11-23T09:00:00", "start", "--project", "acme", "fix", "login")
        tt(self.home, "2026-11-23T10:30:00", "stop")
        out = tt(self.home, "2026-11-23T11:00:00", "report", "--by", "project").stdout
        self.assertIn("acme", out)
        self.assertIn("1.50h", out)
        env = dict(os.environ, TT_HOME=self.home, PYTHONDONTWRITEBYTECODE="1")
        inv = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "invoice.py"),
                              "--week", "2026-11-23", "--rate", "100"], capture_output=True, text=True, env=env)
        self.assertEqual(inv.returncode, 0, inv.stderr)
        self.assertIn("Hours:  1.50", inv.stdout)

    def test_stop_timer_started_by_old_version(self):
        with open(os.path.join(self.home, "current.json"), "w") as fh:
            fh.write('{"start": "2026-11-23T14:00:00", "note": "old timer"}')
        r = tt(self.home, "2026-11-23T15:00:00", "stop")
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
