"""Server-side sessions stored in a JSON file."""
import json
import os
import secrets
import time

from .config import load_settings

COOKIE = "hd_session"


def _load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return {}


def _save(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh)
    os.replace(tmp, path)


def cookie_header(sid):
    # Browser-side lifetime; matches the 30 minute idle timeout.
    return "%s=%s; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=1800" % (COOKIE, sid)


def create_session(user, now=None):
    """Create a session for ``user``; return (sid, Set-Cookie header value)."""
    settings = load_settings()
    now = time.time() if now is None else now
    store = _load(settings["session_store"])
    sid = secrets.token_urlsafe(24)
    store[sid] = {"user": user, "created": now, "last_seen": now}
    _save(settings["session_store"], store)
    return sid, cookie_header(sid)


def is_expired(record, now=None):
    settings = load_settings()
    now = time.time() if now is None else now
    return now - record["last_seen"] > settings["session_ttl_minutes"] * 60


def touch(sid, now=None):
    """Return the session's user and refresh it, or None if missing/expired."""
    settings = load_settings()
    now = time.time() if now is None else now
    store = _load(settings["session_store"])
    record = store.get(sid)
    if record is None or is_expired(record, now):
        return None
    record["last_seen"] = now
    _save(settings["session_store"], store)
    return record["user"]
