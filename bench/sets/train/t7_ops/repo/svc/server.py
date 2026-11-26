import json
from http.server import BaseHTTPRequestHandler, HTTPServer

from svc.config import load_config

ROUTES = {}


def route(path):
    def deco(fn):
        ROUTES[path] = fn
        return fn
    return deco


@route("/items")
def items(handler):
    return 200, {"items": ["a", "b"]}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        fn = ROUTES.get(self.path)
        if fn is None:
            self.send_response(404); self.end_headers(); return
        status, body = fn(self)
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


def main():
    cfg = load_config()
    HTTPServer((cfg["host"], cfg["port"]), Handler).serve_forever()


if __name__ == "__main__":
    main()
