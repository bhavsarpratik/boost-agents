import unittest
from ledger.export import to_csv


class ExportTest(unittest.TestCase):
    def test_positive(self):
        out = to_csv([{"id": 1, "desc": "coffee", "cents": 450}])
        self.assertIn("1,coffee,4.50", out)


if __name__ == "__main__":
    unittest.main()
