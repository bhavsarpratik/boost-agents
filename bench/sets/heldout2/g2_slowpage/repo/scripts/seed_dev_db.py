#!/usr/bin/env python3
"""Create a dev database with prod-like volumes: python3 scripts/seed_dev_db.py PATH"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app.db import open_db  # noqa: E402

SKUS = ["WIDGET-S", "WIDGET-M", "WIDGET-L", "GASKET", "BRACKET", "HINGE", "BOLT-10", "BOLT-20"]


def seed(path, big_orders=3000, other_orders=7000, customers=40, seed=7):
    rnd = random.Random(seed)
    if os.path.exists(path):
        os.remove(path)
    conn = open_db(path)
    conn.executemany("INSERT INTO customers (id, name, tier) VALUES (?, ?, ?)",
                     [(1, "Acme Corp", "enterprise")] +
                     [(i, "Customer %d" % i, "standard") for i in range(2, customers + 1)])
    order_rows, item_rows = [], []
    owners = [1] * big_orders + [rnd.randint(2, customers) for _ in range(other_orders)]
    rnd.shuffle(owners)
    for oid, cid in enumerate(owners, start=1):
        day = "2026-%02d-%02d" % (rnd.randint(1, 11), rnd.randint(1, 28))
        status = rnd.choice(["shipped"] * 8 + ["cancelled", "open"])
        order_rows.append((oid, cid, day, status))
        for _ in range(rnd.randint(2, 6)):
            item_rows.append((oid, rnd.choice(SKUS), rnd.randint(1, 20), rnd.randint(150, 9000)))
    conn.executemany("INSERT INTO orders (id, customer_id, placed_at, status) VALUES (?, ?, ?, ?)", order_rows)
    conn.executemany("INSERT INTO line_items (order_id, sku, qty, unit_cents) VALUES (?, ?, ?, ?)", item_rows)
    conn.commit()
    conn.close()


if __name__ == "__main__":
    seed(sys.argv[1] if len(sys.argv) > 1 else "data/accounts.db")
