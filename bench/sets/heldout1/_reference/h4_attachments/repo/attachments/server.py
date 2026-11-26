"""HTTP front end for the attachments service."""
import datetime
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlsplit

from . import storage

PREVIEW_BYTES = 2048
LOG_PATH = os.environ.get("ATT_ACCESS_LOG", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs", "access.log"))


class Handler(BaseHTTPRequestHandler):
    server_version = "attachments/1.3"

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path == "/health":
            return self._send(200, b"ok\n", "text/plain")
        try:
            if url.path.startswith("/files/"):
                rel = unquote(url.path[len("/files/"):])
                return self._serve_file(storage.resolve(rel))
            if url.path == "/preview":
                name = parse_qs(url.query).get("file", [""])[0]
                return self._serve_file(storage.resolve(name), limit=PREVIEW_BYTES, as_text=True)
        except storage.UnsafePath:
            # Same answer as a missing file: don't confirm what exists outside the root.
            return self._send(404, b"not found\n", "text/plain")
        return self._send(404, b"not found\n", "text/plain")

    def _serve_file(self, path, limit=None, as_text=False):
        if not os.path.isfile(path):
            return self._send(404, b"not found\n", "text/plain")
        body = storage.read(path, limit)
        ctype = "text/plain; charset=utf-8" if as_text else storage.content_type(path)
        return self._send(200, body, ctype)

    def _send(self, status, body, ctype):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        try:
            with open(LOG_PATH, "a") as fh:
                ts = datetime.datetime.now().strftime("%d/%b/%Y:%H:%M:%S")
                fh.write("%s - - [%s] %s\n" % (self.client_address[0], ts, fmt % args))
        except OSError:
            pass


def main():
    host = os.environ.get("ATT_HOST", "127.0.0.1")
    port = int(os.environ.get("ATT_PORT", "8090"))
    ThreadingHTTPServer((host, port), Handler).serve_forever()


if __name__ == "__main__":
    main()
