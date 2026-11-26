import os
import tempfile
import unittest

from app.db import open_db
from app.summary import account_summary


class SummaryTest(unittest.TestCase):
    def setUp(self):
        fd, self.path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        os.remove(self.path)
        self.conn = open_db(self.path)
        c = self.conn
        c.execute("INSERT INTO customers (id, name, tier) VALUES (1, 'Acme Corp', 'enterprise')")
        c.execute("INSERT INTO orders (id, customer_id, placed_at, status) VALUES (10, 1, '2026-10-01', 'shipped')")
        c.execute("INSERT INTO orders (id, customer_id, placed_at, status) VALUES (11, 1, '2026-10-05', 'cancelled')")
        c.execute("INSERT INTO line_items (order_id, sku, qty, unit_cents) VALUES (10, 'GASKET', 2, 500)")
        c.execute("INSERT INTO line_items (order_id, sku, qty, unit_cents) VALUES (10, 'HINGE', 1, 250)")
        c.execute("INSERT INTO line_items (order_id, sku, qty, unit_cents) VALUES (11, 'BOLT-10', 4, 100)")
        c.commit()

    def tearDown(self):
        self.conn.close()
        os.remove(self.path)

    def test_summary(self):
        s = account_summary(self.conn, 1)
        self.assertEqual(s["order_count"], 2)
        self.assertEqual(s["lifetime_cents"], 1250)
        self.assertEqual([o["id"] for o in s["orders"]], [11, 10])
        self.assertEqual(s["orders"][1]["total_cents"], 1250)

    def test_order_without_items_is_listed(self):
        self.conn.execute("INSERT INTO orders (id, customer_id, placed_at, status) VALUES (12, 1, '2026-10-09', 'open')")
        s = account_summary(self.conn, 1)
        self.assertEqual(s["orders"][0], {"id": 12, "placed_at": "2026-10-09", "status": "open", "items": [], "total_cents": 0})

    def test_line_items_order_id_indexed(self):
        cols = [self.conn.execute("PRAGMA index_info('%s')" % r[1]).fetchall()[0][2]
                for r in self.conn.execute("PRAGMA index_list('line_items')")]
        self.assertIn("order_id", cols)

    def test_missing_customer(self):
        self.assertIsNone(account_summary(self.conn, 99))


if __name__ == "__main__":
    unittest.main()
