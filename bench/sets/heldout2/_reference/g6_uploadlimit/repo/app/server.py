"""Upload service. POST /api/upload with the raw file body and an X-Filename header."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from app import config
from app.uploads import UploadError, save_upload

# Refuse absurd bodies before reading them into memory: the upload limit plus
# a little headroom for the multipart framing the portal adds. Derived from
# config so it can no longer drift from max_upload_mb.
REQUEST_HEADROOM_BYTES = 2 * 1024 * 1024


def max_request_bytes():
    return config.max_upload_bytes() + REQUEST_HEADROOM_BYTES


def check_content_length(n):
    return 0 <= n <= max_request_bytes()


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/api/upload":
            return self._json(404, {"error": "not found"})
        try:
            length = int(self.headers.get("Content-Length", "-1"))
        except ValueError:
            length = -1
        if not check_content_length(length):
            return self._json(413, {"error": "request too large"})
        data = self.rfile.read(length)
        try:
            name = save_upload(self.headers.get("X-Filename", "upload"), data)
        except UploadError as e:
            return self._json(e.status, {"error": str(e)})
        self._json(201, {"id": name})

    def _json(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def main():
    port = config.load().getint("server", "port")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
