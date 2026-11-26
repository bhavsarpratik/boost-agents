"""Date helpers for carrier feeds."""
from datetime import datetime

# Carriers send US-style dates. Fall back to day-first for the odd
# hand-edited file that slips through (see ops ticket SHIP-88).
_FORMATS = ("%m/%d/%Y", "%d/%m/%Y")


def parse_ship_date(value):
    """Parse a carrier ship date such as ``11/05/2026``."""
    value = value.strip()
    for fmt in _FORMATS:
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            pass
    raise ValueError("unrecognised ship date: %r" % (value,))
