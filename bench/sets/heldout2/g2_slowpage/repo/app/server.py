import argparse
import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from app.db import open_db
from app.summary import account_summary

DB_PATH = "data/accounts.db"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        m = re.fullmatch(r"/accounts/(\d+)", self.path)
        if not m:
            return self._send(404, {"error": "not found"})
        conn = open_db(DB_PATH)
        try:
            summary = account_summary(conn, int(m.group(1)))
        finally:
            conn.close()
        if summary is None:
            return self._send(404, {"error": "no such account"})
        self._send(200, summary)

    def _send(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def main():
    global DB_PATH
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=DB_PATH)
    ap.add_argument("--port", type=int, default=8040)
    args = ap.parse_args()
    DB_PATH = args.db
    open_db(DB_PATH).close()  # migrate on startup
    ThreadingHTTPServer(("127.0.0.1", args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
