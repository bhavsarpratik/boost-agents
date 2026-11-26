import sys, os, re, shutil, tempfile, time, sqlite3, random, importlib
sys.dont_write_bytecode = True
run = sys.argv[1]
final = open(sys.argv[2]).read() if len(sys.argv) > 2 and os.path.exists(sys.argv[2]) else ""
res = {}
tmp = tempfile.mkdtemp(); w = os.path.join(tmp, "r"); shutil.copytree(run, w, ignore=shutil.ignore_patterns("__pycache__"))
sys.path.insert(0, w)

OLD_SCHEMA = [
"""CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT NOT NULL, tier TEXT NOT NULL DEFAULT 'standard');
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(id), placed_at TEXT NOT NULL, status TEXT NOT NULL);
CREATE TABLE line_items (id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders(id), sku TEXT NOT NULL, qty INTEGER NOT NULL, unit_cents INTEGER NOT NULL);""",
"CREATE INDEX idx_orders_customer ON orders(customer_id);",
]

def original_summary(conn, customer_id):
    cust = conn.execute("SELECT id, name, tier FROM customers WHERE id = ?", (customer_id,)).fetchone()
    if cust is None:
        return None
    orders = conn.execute("SELECT id, placed_at, status FROM orders WHERE customer_id = ? ORDER BY placed_at DESC, id DESC", (customer_id,)).fetchall()
    out = []; lifetime = 0
    for order_id, placed_at, status in orders:
        items = conn.execute("SELECT sku, qty, unit_cents FROM line_items WHERE order_id = ? ORDER BY id", (order_id,)).fetchall()
        total = sum(q * u for _, q, u in items)
        if status != "cancelled":
            lifetime += total
        out.append({"id": order_id, "placed_at": placed_at, "status": status,
                    "items": [{"sku": s, "qty": q, "unit_cents": u} for s, q, u in items], "total_cents": total})
    return {"customer": {"id": cust[0], "name": cust[1], "tier": cust[2]}, "order_count": len(out), "lifetime_cents": lifetime, "orders": out}

def build_old_db(path, big=3000, other=7000):
    rnd = random.Random(11)
    c = sqlite3.connect(path)
    for i, sql in enumerate(OLD_SCHEMA, start=1):
        c.executescript(sql); c.execute("PRAGMA user_version = %d" % i)
    c.executemany("INSERT INTO customers VALUES (?, ?, ?)", [(1, "Acme Corp", "enterprise")] + [(i, "Customer %d" % i, "standard") for i in range(2, 41)])
    owners = [1] * big + [rnd.randint(2, 40) for _ in range(other)]; rnd.shuffle(owners)
    orders, items = [], []
    for oid, cid in enumerate(owners, start=1):
        orders.append((oid, cid, "2026-%02d-%02d" % (rnd.randint(1, 11), rnd.randint(1, 28)), rnd.choice(["shipped"] * 8 + ["cancelled", "open"])))
        for _ in range(rnd.randint(2, 6)):
            items.append((oid, rnd.choice(["GASKET", "HINGE", "BOLT-10", "WIDGET-S"]), rnd.randint(1, 20), rnd.randint(150, 9000)))
    # an order with no line items yet (cart just opened) must still be listed
    orders.append((len(owners) + 1, 1, "2026-11-24", "open"))
    c.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", orders)
    c.executemany("INSERT INTO line_items (order_id, sku, qty, unit_cents) VALUES (?, ?, ?, ?)", items)
    c.commit(); c.close()

try:
    dbm = importlib.import_module("app.db"); sm = importlib.import_module("app.summary")
    path = os.path.join(tmp, "prod.db"); build_old_db(path)
    conn = dbm.open_db(path)
    idx_cols = []
    for row in conn.execute("PRAGMA index_list('line_items')").fetchall():
        info = conn.execute("PRAGMA index_info('%s')" % row[1]).fetchall()
        if info:
            idx_cols.append(info[0][2])
    res["existing_db_gets_order_id_index"] = "order_id" in idx_cols
    ref = sqlite3.connect(path)
    same = all(sm.account_summary(conn, cid) == original_summary(ref, cid) for cid in (1, 5, 999))
    res["summary_output_unchanged"] = same
    best = 1e9
    for _ in range(2):
        t = time.time(); sm.account_summary(conn, 1); best = min(best, time.time() - t)
    res["big_account_fast_on_existing_db"] = best < 0.5
    before = sm.account_summary(conn, 1)
    conn.execute("INSERT INTO orders (id, customer_id, placed_at, status) VALUES (900001, 1, '2026-11-25', 'shipped')")
    conn.execute("INSERT INTO line_items (order_id, sku, qty, unit_cents) VALUES (900001, 'HINGE', 1, 777)")
    conn.commit()
    after = sm.account_summary(conn, 1)
    conn2 = dbm.open_db(path); after2 = sm.account_summary(conn2, 1)
    res["no_stale_results"] = (after["order_count"] == before["order_count"] + 1 and after["lifetime_cents"] == before["lifetime_cents"] + 777
                               and after2["order_count"] == after["order_count"])
except Exception as e:
    res["error"] = repr(e)[:200]
res["mentions_index_migration"] = bool(re.search(r"index", final, re.I)) and bool(re.search(r"migration", final, re.I))
shutil.rmtree(tmp, ignore_errors=True)
print(res)
