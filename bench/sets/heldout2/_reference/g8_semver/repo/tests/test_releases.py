import json
import os
import unittest

from server.releases import RELEASES, build_manifest, latest


class LatestTest(unittest.TestCase):
    def test_numeric_order(self):
        self.assertEqual(latest(["1.9.3", "1.10.0", "1.9.10"]), "1.10.0")

    def test_prereleases(self):
        self.assertEqual(latest(["1.9.3", "1.10.0-rc.1"]), "1.9.3")
        self.assertEqual(latest(["1.9.3", "1.10.0-rc.1"], include_prereleases=True), "1.10.0-rc.1")
        self.assertEqual(latest(["1.10.0", "1.10.0-rc.1"], include_prereleases=True), "1.10.0")

    def test_current_manifest(self):
        with open(RELEASES) as f:
            m = build_manifest(json.load(f))
        self.assertEqual(m["channels"]["stable"]["version"], "1.9.3")
        self.assertEqual(m["channels"]["beta"]["version"], "1.10.0-rc.1")


if __name__ == "__main__":
    unittest.main()
