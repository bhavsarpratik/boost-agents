"""Minimal HTTP server: login, whoami, static files."""
import json
import os
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import sessions
from .config import ROOT, load_settings

STATIC = os.path.join(ROOT, "static")


class Handler(BaseHTTPRequestHandler):
    def _json(self, status, payload, cookie=None):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(body)

    def _sid(self):
        jar = SimpleCookie(self.headers.get("Cookie", ""))
        return jar[sessions.COOKIE].value if sessions.COOKIE in jar else None

    def do_POST(self):
        if self.path == "/api/login":
            length = int(self.headers.get("Content-Length", "0"))
            user = json.loads(self.rfile.read(length) or b"{}").get("user", "")
            if not user:
                return self._json(400, {"error": "user required"})
            sid, cookie = sessions.create_session(user)
            return self._json(200, {"user": user}, cookie)
        self._json(404, {"error": "not found"})

    def do_GET(self):
        if self.path == "/api/me":
            sid = self._sid()
            user = sessions.touch(sid) if sid else None
            if not user:
                return self._json(401, {"error": "login required"})
            return self._json(200, {"user": user, "idle_timeout_seconds": sessions.ttl_seconds()},
                              sessions.cookie_header(sid))
        name = "index.html" if self.path == "/" else self.path.lstrip("/")
        path = os.path.join(STATIC, os.path.basename(name))
        if not os.path.isfile(path):
            return self._json(404, {"error": "not found"})
        with open(path, "rb") as fh:
            body = fh.read()
        self.send_response(200)
        self.send_header("Content-Type", "text/html" if path.endswith(".html") else "application/javascript")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    s = load_settings()
    ThreadingHTTPServer((s["host"], s["port"]), Handler).serve_forever()


if __name__ == "__main__":
    main()
