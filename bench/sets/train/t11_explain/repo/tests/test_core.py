import time
import unittest
from tagger.core import normalize, stamp


class CoreTest(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(normalize([" Alpha", "beta", "ALPHA", "gamma "]), ["alpha", "beta", "gamma"])

    def test_stamp(self):
        before = time.time()
        r = stamp({"id": 1})
        self.assertGreaterEqual(r["tagged_at"], before)


if __name__ == "__main__":
    unittest.main()
