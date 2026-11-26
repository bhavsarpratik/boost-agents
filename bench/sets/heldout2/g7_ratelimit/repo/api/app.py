"""WSGI app for the quotes API."""
import json
import logging
import os
import random
import time
from datetime import datetime, timezone
from urllib.parse import parse_qs

from api import ratelimit

log = logging.getLogger("quotes.access")


def _respond(start_response, status, body):
    data = json.dumps(body).encode()
    start_response(status, [("Content-Type", "application/json"), ("Content-Length", str(len(data)))])
    return [data]


def app(environ, start_response):
    started = time.time()
    key = environ.get("HTTP_X_API_KEY", "")
    path = environ.get("PATH_INFO", "/")
    if not key:
        status, body = "401 Unauthorized", {"error": "missing X-API-Key"}
    elif not ratelimit.allow(key):
        status, body = "429 Too Many Requests", {"error": "rate limit exceeded"}
    elif path == "/v1/quotes":
        symbol = parse_qs(environ.get("QUERY_STRING", "")).get("symbol", ["?"])[0]
        status, body = "200 OK", {"symbol": symbol, "price": round(random.uniform(10, 500), 2)}
    else:
        status, body = "404 Not Found", {"error": "not found"}
    qs = environ.get("QUERY_STRING", "")
    log.info("%s pid=%d key=%s %s %s %s %dms",
             datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z",
             os.getpid(), key or "-", environ.get("REQUEST_METHOD", "GET"),
             path + ("?" + qs if qs else ""), status.split()[0], (time.time() - started) * 1000)
    return _respond(start_response, status, body)
