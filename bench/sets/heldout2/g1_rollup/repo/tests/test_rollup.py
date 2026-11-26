import unittest

from regional import regional_totals
from top_accounts import top_accounts

CUSTOMERS = [
    {"customer_id": "1042", "name": "Acme Corp", "region": "WEST"},
    {"customer_id": "2210", "name": "Cobalt Labs", "region": "EAST"},
]


class RollupTest(unittest.TestCase):
    def test_regional_totals(self):
        orders = [
            {"customer_id": "1042", "amount_cents": 1500},
            {"customer_id": "2210", "amount_cents": 250},
            {"customer_id": "1042", "amount_cents": 100},
        ]
        self.assertEqual(regional_totals(orders, CUSTOMERS), {"EAST": 250, "WEST": 1600})

    def test_unknown_customer(self):
        orders = [{"customer_id": "9999", "amount_cents": 5}]
        self.assertEqual(regional_totals(orders, CUSTOMERS), {"UNKNOWN": 5})

    def test_top_accounts(self):
        orders = [
            {"customer_id": "2210", "amount_cents": 900},
            {"customer_id": "1042", "amount_cents": 100},
        ]
        self.assertEqual(top_accounts(orders, CUSTOMERS, n=1), [("Cobalt Labs", 900)])


if __name__ == "__main__":
    unittest.main()
