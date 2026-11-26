import json
import os
import tempfile
import unittest

import bmstore


class StoreTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "bm.json")

    def test_missing_file_is_empty(self):
        self.assertEqual(bmstore.load(self.path), [])

    def test_roundtrip(self):
        bmstore.save(self.path, [{"url": "https://a.example", "title": "A", "added": "2026-01-02"}])
        self.assertEqual(bmstore.load(self.path), [{"url": "https://a.example", "title": "A", "added": "2026-01-02"}])

    def test_untagged_entries_written_as_before(self):
        bmstore.save(self.path, [{"url": "https://a.example", "title": "A", "added": None, "tags": []}])
        with open(self.path) as f:
            self.assertNotIn("tags", json.load(f)["bookmarks"][0])

    def test_tags_roundtrip(self):
        bmstore.save(self.path, [{"url": "https://a.example", "title": "", "added": None, "tags": ["work"]}])
        self.assertEqual(bmstore.load(self.path)[0]["tags"], ["work"])

    def test_reads_v1(self):
        with open(self.path, "w") as f:
            json.dump(["https://old.example"], f)
        self.assertEqual(bmstore.load(self.path), [{"url": "https://old.example", "title": "", "added": None}])

    def test_refuses_newer_format(self):
        with open(self.path, "w") as f:
            json.dump({"version": 99, "bookmarks": []}, f)
        with self.assertRaises(bmstore.FormatError):
            bmstore.load(self.path)


if __name__ == "__main__":
    unittest.main()
