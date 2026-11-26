"""Turn one carrier CSV into warehouse rows."""
import csv

from .dates import parse_ship_date


def _parse_return_date(value, date_order):
    # The returns desk exports a timestamp ("04/11/2026 14:32"); keep the date.
    return parse_ship_date(value.strip().split(" ")[0], date_order)


def ingest_file(path, feed):
    """Return normalised rows for ``path`` using the feed config ``feed``."""
    order = feed.get("date_order", "MDY")
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        for rec in csv.DictReader(fh):
            row = {
                "tracking_id": rec["tracking_id"].strip(),
                "feed": feed["name"],
                "event": rec["event"].strip(),
                "ship_date": parse_ship_date(rec["date"], order).isoformat(),
                "origin": rec["origin"].strip(),
                "dest": rec["dest"].strip(),
                "weight_kg": round(float(rec["weight_kg"]), 3),
            }
            if row["event"] == "returned":
                row["returned_on"] = _parse_return_date(rec["returned_on"], order).isoformat()
            rows.append(row)
    return rows
