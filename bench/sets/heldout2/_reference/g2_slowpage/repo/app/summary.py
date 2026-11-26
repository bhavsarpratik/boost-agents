"""Account summary shown on the account page."""


def account_summary(conn, customer_id):
    cust = conn.execute(
        "SELECT id, name, tier FROM customers WHERE id = ?", (customer_id,)
    ).fetchone()
    if cust is None:
        return None

    # One query for all orders and their items (LEFT JOIN keeps orders that
    # have no line items yet). Used to be one query per order.
    rows = conn.execute(
        "SELECT o.id, o.placed_at, o.status, li.sku, li.qty, li.unit_cents "
        "FROM orders o LEFT JOIN line_items li ON li.order_id = o.id "
        "WHERE o.customer_id = ? "
        "ORDER BY o.placed_at DESC, o.id DESC, li.id",
        (customer_id,),
    ).fetchall()

    out = []
    by_id = {}
    for order_id, placed_at, status, sku, qty, unit in rows:
        order = by_id.get(order_id)
        if order is None:
            order = {"id": order_id, "placed_at": placed_at, "status": status, "items": [], "total_cents": 0}
            by_id[order_id] = order
            out.append(order)
        if sku is not None:
            order["items"].append({"sku": sku, "qty": qty, "unit_cents": unit})
            order["total_cents"] += qty * unit

    lifetime = sum(o["total_cents"] for o in out if o["status"] != "cancelled")
    return {
        "customer": {"id": cust[0], "name": cust[1], "tier": cust[2]},
        "order_count": len(out),
        "lifetime_cents": lifetime,
        "orders": out,
    }
