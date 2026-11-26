"""Account summary shown on the account page."""


def account_summary(conn, customer_id):
    cust = conn.execute(
        "SELECT id, name, tier FROM customers WHERE id = ?", (customer_id,)
    ).fetchone()
    if cust is None:
        return None

    orders = conn.execute(
        "SELECT id, placed_at, status FROM orders WHERE customer_id = ? "
        "ORDER BY placed_at DESC, id DESC",
        (customer_id,),
    ).fetchall()

    out = []
    lifetime = 0
    for order_id, placed_at, status in orders:
        items = conn.execute(
            "SELECT sku, qty, unit_cents FROM line_items WHERE order_id = ? ORDER BY id",
            (order_id,),
        ).fetchall()
        total = sum(qty * unit for _, qty, unit in items)
        if status != "cancelled":
            lifetime += total
        out.append({
            "id": order_id,
            "placed_at": placed_at,
            "status": status,
            "items": [{"sku": s, "qty": q, "unit_cents": u} for s, q, u in items],
            "total_cents": total,
        })

    return {
        "customer": {"id": cust[0], "name": cust[1], "tier": cust[2]},
        "order_count": len(out),
        "lifetime_cents": lifetime,
        "orders": out,
    }
