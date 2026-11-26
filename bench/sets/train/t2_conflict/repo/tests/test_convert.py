import unittest
from units.convert import convert


class ConvertTest(unittest.TestCase):
    def test_km_to_m(self):
        self.assertAlmostEqual(convert(2, "km", "m"), 2000)

    def test_ft_to_m(self):
        self.assertAlmostEqual(convert(10, "ft", "m"), 3.048)

    def test_mile_to_km(self):
        self.assertEqual(round(convert(1, "mile", "km"), 2), 1.6)


if __name__ == "__main__":
    unittest.main()
