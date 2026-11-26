"""CSV loaders for the billing and CRM exports."""
import csv


def _read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_orders(paths):
    rows = []
    for path in paths:
        for row in _read(path):
            row["amount_cents"] = int(row["amount_cents"])
            rows.append(row)
    return rows


def load_customers(path):
    return _read(path)
