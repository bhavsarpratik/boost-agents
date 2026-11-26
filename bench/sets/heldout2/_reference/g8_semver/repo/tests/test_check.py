import unittest

from updater.check import pick_update

MANIFEST = {
    "channels": {
        "stable": {"version": "1.9.3", "url": "https://updates.example.com/desk-1.9.3.pkg"},
    }
}


class PickUpdateTest(unittest.TestCase):
    def test_offers_newer_release(self):
        self.assertEqual(pick_update("1.9.2", MANIFEST)["version"], "1.9.3")

    def test_up_to_date(self):
        self.assertIsNone(pick_update("1.9.3", MANIFEST))

    def test_unknown_channel(self):
        self.assertIsNone(pick_update("1.9.2", MANIFEST, channel="nightly"))


if __name__ == "__main__":
    unittest.main()
