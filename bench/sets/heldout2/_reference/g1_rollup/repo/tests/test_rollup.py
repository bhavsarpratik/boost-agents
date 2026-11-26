import csv
import os
import tempfile
import unittest

from sources import load_customers, load_orders, normalize_customer_id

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


class CustomerIdTest(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(normalize_customer_id("00001042"), "1042")
        self.assertEqual(normalize_customer_id("1042"), "1042")
        self.assertEqual(normalize_customer_id("R-77"), "R-77")

    def test_padded_billing_ids_join_crm(self):
        d = tempfile.mkdtemp()
        orders = os.path.join(d, "orders_2026-11-23.csv")
        with open(orders, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["order_id", "customer_id", "amount_cents", "placed_at"])
            w.writerow(["LG-1", "00001042", "700", "2026-11-23T01:00:00Z"])
            w.writerow(["LG-2", "R-77", "5", "2026-11-23T01:00:00Z"])
        crm = os.path.join(d, "customers.csv")
        with open(crm, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["customer_id", "name", "region"])
            w.writerow(["1042", "Acme Corp", "WEST"])
            w.writerow(["R-77", "Granite Resellers", "SOUTH"])
        totals = regional_totals(load_orders([orders]), load_customers(crm))
        self.assertEqual(totals, {"SOUTH": 5, "WEST": 700})


if __name__ == "__main__":
    unittest.main()
