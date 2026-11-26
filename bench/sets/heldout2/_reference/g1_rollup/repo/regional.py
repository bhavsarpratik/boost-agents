from collections import defaultdict


def regional_totals(orders, customers):
    """Sum order amounts (cents) by the customer's CRM region."""
    region_of = {c["customer_id"]: c["region"] for c in customers}
    totals = defaultdict(int)
    for order in orders:
        totals[region_of.get(order["customer_id"], "UNKNOWN")] += order["amount_cents"]
    return dict(sorted(totals.items()))
