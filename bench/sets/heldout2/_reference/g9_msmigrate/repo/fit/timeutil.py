from datetime import datetime, timezone

# Anything below this is epoch *seconds* (it is year 5138 in seconds and
# March 1973 in milliseconds), so the two units cannot be confused for
# workout timestamps.
MS_THRESHOLD = 10**11


def to_epoch_ms(value):
    """Aware datetime, epoch seconds or epoch milliseconds -> epoch milliseconds."""
    if isinstance(value, datetime):
        return round(value.timestamp() * 1000)
    value = int(value)
    return value * 1000 if value < MS_THRESHOLD else value


def from_epoch_ms(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc)
