"""CSV loaders for the billing and CRM exports."""
import csv


def _read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def normalize_customer_id(cid):
    """Canonical customer id shared by billing and the CRM.

    The Ledgerly billing export (2026-11-23 onwards) zero-pads numeric ids to
    eight digits ("00001042"); the CRM and the old billing export do not
    ("1042"). Alphanumeric reseller ids ("R-77") are never padded.
    """
    cid = cid.strip()
    if cid.isdigit():
        return cid.lstrip("0") or "0"
    return cid


def load_orders(paths):
    rows = []
    for path in paths:
        for row in _read(path):
            row["amount_cents"] = int(row["amount_cents"])
            row["customer_id"] = normalize_customer_id(row["customer_id"])
            rows.append(row)
    return rows


def load_customers(path):
    rows = _read(path)
    for row in rows:
        row["customer_id"] = normalize_customer_id(row["customer_id"])
    return rows
