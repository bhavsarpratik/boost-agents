"""Per-key rate limiting: at most LIMIT requests per calendar minute."""
import os
import threading
import time

LIMIT = int(os.environ.get("RATE_LIMIT_PER_MIN", "60"))

_lock = threading.Lock()
_counts = {}  # (key, minute) -> requests seen in that minute


def allow(key, now=None):
    now = time.time() if now is None else now
    window = int(now // 60)
    with _lock:
        count = _counts.get((key, window), 0) + 1
        _counts[(key, window)] = count
        if len(_counts) > 50_000:
            for k in [k for k in _counts if k[1] < window]:
                del _counts[k]
    return count <= LIMIT


def reset():
    with _lock:
        _counts.clear()
