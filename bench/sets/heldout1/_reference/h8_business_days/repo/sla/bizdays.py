"""Business-day arithmetic for SLA clocks."""
from datetime import date, timedelta


def load_holidays(path):
    """Read ISO dates from ``path``; ``#`` starts a comment."""
    days = set()
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.split("#", 1)[0].strip()
            if line:
                days.add(date.fromisoformat(line))
    return days


def business_days_between(start, end, holidays=frozenset()):
    """Number of business days in the half-open range [start, end).

    Business days are Monday to Friday, excluding dates in ``holidays``.
    Returns 0 when ``end <= start``.
    """
    if end <= start:
        return 0
    days = (end - start).days
    weeks, rest = divmod(days, 7)
    count = weeks * 5
    for i in range(rest):
        if (start + timedelta(days=weeks * 7 + i)).weekday() < 5:
            count += 1
    # Only a holiday on a weekday removes a business day. The holiday feed
    # lists weekend dates too (2026-07-04 is a Saturday, observed 07-03).
    count -= sum(1 for h in set(holidays) if start <= h < end and h.weekday() < 5)
    return count
