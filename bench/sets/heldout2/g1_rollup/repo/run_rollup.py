#!/usr/bin/env python3
"""Daily sales rollup -> out/rollup_<label>.csv (see README)."""
import argparse
import csv
import os
import re

from regional import regional_totals
from sources import load_customers, load_orders
from top_accounts import top_accounts


def fmt(cents):
    return "%d.%02d" % divmod(cents, 100)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("orders", nargs="+", help="one or more orders_YYYY-MM-DD.csv files")
    ap.add_argument("--customers", default="data/customers.csv")
    ap.add_argument("--out", default="out")
    ap.add_argument("--label", help="output label (default: date of the first orders file)")
    args = ap.parse_args(argv)

    label = args.label or re.search(r"(\d{4}-\d{2}-\d{2})", args.orders[0]).group(1)
    orders = load_orders(args.orders)
    customers = load_customers(args.customers)

    os.makedirs(args.out, exist_ok=True)
    path = os.path.join(args.out, "rollup_%s.csv" % label)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["section", "key", "amount"])
        for region, cents in regional_totals(orders, customers).items():
            w.writerow(["region", region, fmt(cents)])
        for name, cents in top_accounts(orders, customers):
            w.writerow(["top_account", name, fmt(cents)])
    print("wrote", path)


if __name__ == "__main__":
    main()
