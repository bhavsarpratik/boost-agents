import unittest
from shop import pricing
from shop.pricing import Ctx


class PricingTest(unittest.TestCase):
    def setUp(self):
        pricing._price_cache.clear(); pricing._shipping_cache.clear()

    def test_usd(self):
        self.assertEqual(pricing.price("mug", Ctx("USD")), 12.0)

    def test_eur_after_usd(self):
        pricing.price("mug", Ctx("USD"))
        self.assertEqual(pricing.price("mug", Ctx("EUR")), 10.8)


if __name__ == "__main__":
    unittest.main()
