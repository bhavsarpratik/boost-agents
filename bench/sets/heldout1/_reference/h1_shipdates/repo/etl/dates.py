"""Date helpers for carrier feeds."""
from datetime import datetime

# A feed's ``date_order`` (feeds.json) decides how its dates are read.
# No guessing: 05/11/2026 is a valid date in both orders.
_FORMATS = {"MDY": "%m/%d/%Y", "DMY": "%d/%m/%Y"}


def parse_ship_date(value, date_order="MDY"):
    """Parse a carrier date such as ``11/05/2026`` in the feed's order.

    ISO dates (``2026-11-05``) are accepted for any feed.
    """
    value = value.strip()
    try:
        fmt = _FORMATS[date_order]
    except KeyError:
        raise ValueError("unknown date_order: %r" % (date_order,))
    for candidate in (fmt, "%Y-%m-%d"):
        try:
            return datetime.strptime(value, candidate).date()
        except ValueError:
            pass
    raise ValueError("unrecognised %s date: %r" % (date_order, value))
