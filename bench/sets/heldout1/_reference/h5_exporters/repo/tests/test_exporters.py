import csv
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from reports import exporters
import run_jobs

ROWS = [{"id": "1", "name": "a, b"}, {"id": "2", "name": "c"}]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class ExporterTest(unittest.TestCase):
    def test_csv(self):
        buf = io.StringIO()
        exporters.to_csv(ROWS, buf)
        self.assertEqual(list(csv.DictReader(io.StringIO(buf.getvalue()))), ROWS)

    def test_csv_delimiter(self):
        buf = io.StringIO()
        exporters.to_csv(ROWS, buf, delimiter=";")
        self.assertEqual(buf.getvalue().splitlines()[0], "id;name")

    def test_json(self):
        buf = io.StringIO()
        exporters.to_json(ROWS, out=buf)
        self.assertEqual(json.loads(buf.getvalue()), ROWS)

    def test_markdown(self):
        buf = io.StringIO()
        exporters.to_markdown(ROWS, buf)
        self.assertEqual(buf.getvalue().splitlines()[0], "| id | name |")


class CallerTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)

    def test_cli_stdout(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "cli.py"), "export", "orders", "--out", "-"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(r.stdout.startswith("order_id,customer,amount,currency"))

    def test_every_job_in_jobs_json_runs(self):
        with open(os.path.join(ROOT, "jobs.json")) as fh:
            jobs = json.load(fh)["jobs"]
        cwd = os.getcwd()
        os.chdir(self.dir)
        self.addCleanup(os.chdir, cwd)
        for job in jobs:
            self.assertGreater(run_jobs.run_job(job), 0, job["name"])
        with open("out/orders.csv") as fh:
            self.assertEqual(fh.readline().strip(), "order_id;customer;amount;currency")
        with open("out/finance.tsv") as fh:
            self.assertEqual(fh.readline(), "order_id\tamount\tcurrency\n")


if __name__ == "__main__":
    unittest.main()
