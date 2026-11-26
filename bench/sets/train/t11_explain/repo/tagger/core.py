import time


def normalize(tags):
    """Lowercase, strip, and de-duplicate tags."""
    cleaned = {t.strip().lower() for t in tags if t.strip()}
    return list(cleaned)


def stamp(record):
    record = dict(record)
    record["tagged_at"] = time.time()
    return record
