from collections import Counter


def top_accounts(orders, customers, n=5):
    """Return [(customer name, cents)] for the n biggest spenders."""
    names = {}
    for c in customers:
        names[c["customer_id"]] = c["name"]
    spend = Counter()
    for order in orders:
        spend[order["customer_id"]] += order["amount_cents"]
    return [(names.get(cid, "UNKNOWN"), cents) for cid, cents in spend.most_common(n)]
