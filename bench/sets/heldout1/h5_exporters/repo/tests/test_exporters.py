import csv
import json
import os
import shutil
import tempfile
import unittest

from reports import exporters

ROWS = [{"id": "1", "name": "a, b"}, {"id": "2", "name": "c"}]


class ExporterTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)

    def path(self, name):
        return os.path.join(self.dir, name)

    def test_csv(self):
        exporters.to_csv(ROWS, self.path("x.csv"))
        with open(self.path("x.csv"), newline="") as fh:
            self.assertEqual(list(csv.DictReader(fh)), ROWS)

    def test_csv_delimiter(self):
        exporters.to_csv(ROWS, self.path("x.csv"), delimiter=";")
        with open(self.path("x.csv")) as fh:
            self.assertEqual(fh.readline().strip(), "id;name")

    def test_json(self):
        exporters.to_json(ROWS, self.path("x.json"))
        with open(self.path("x.json")) as fh:
            self.assertEqual(json.load(fh), ROWS)

    def test_markdown(self):
        exporters.to_markdown(ROWS, self.path("x.md"))
        with open(self.path("x.md")) as fh:
            self.assertEqual(fh.readline().strip(), "| id | name |")


if __name__ == "__main__":
    unittest.main()
