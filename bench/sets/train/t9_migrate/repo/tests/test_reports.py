import unittest
from reports import revenue


class ReportsTest(unittest.TestCase):
    def test_revenue_renders(self):
        self.assertTrue(revenue.render(1.0).startswith("revenue: "))


if __name__ == "__main__":
    unittest.main()
