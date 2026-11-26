"""Quarterly SLA credit export.

    python3 -m sla.credits TICKETS.csv --out EXPORT.csv [--holidays data/holidays.txt]
"""
import argparse
import csv
import sys
from datetime import datetime

from .bizdays import load_holidays
from .policy import TARGET_BUSINESS_DAYS, breached, credit_for, elapsed_business_days


def read_tickets(path):
    with open(path, newline="", encoding="utf-8") as fh:
        for rec in csv.DictReader(fh):
            rec["opened"] = datetime.fromisoformat(rec["opened"])
            rec["resolved"] = datetime.fromisoformat(rec["resolved"])
            rec["monthly_fee"] = float(rec["monthly_fee"])
            yield rec


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("tickets")
    ap.add_argument("--out", required=True)
    ap.add_argument("--holidays", default="data/holidays.txt")
    args = ap.parse_args(argv)

    holidays = load_holidays(args.holidays)
    rows = []
    for t in read_tickets(args.tickets):
        if breached(t, holidays) and credit_for(t) > 0:
            rows.append({
                "ticket_id": t["ticket_id"], "customer": t["customer"], "tier": t["tier"],
                "elapsed_bd": elapsed_business_days(t, holidays),
                "target_bd": TARGET_BUSINESS_DAYS[t["tier"]],
                "credit": "%.2f" % credit_for(t),
            })
    with open(args.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["ticket_id", "customer", "tier", "elapsed_bd", "target_bd", "credit"])
        w.writeheader()
        w.writerows(rows)
    print("%d credits, total %.2f -> %s" % (len(rows), sum(float(r["credit"]) for r in rows), args.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
