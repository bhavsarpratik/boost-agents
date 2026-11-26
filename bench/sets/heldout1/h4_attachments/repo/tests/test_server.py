import http.client
import os
import shutil
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer

from attachments import server


class ServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = tempfile.mkdtemp()
        os.makedirs(os.path.join(cls.root, "invoices"))
        with open(os.path.join(cls.root, "invoices", "a.txt"), "w") as fh:
            fh.write("hello attachment")
        os.environ["ATT_ROOT"] = cls.root
        os.environ["ATT_ACCESS_LOG"] = os.devnull
        server.LOG_PATH = os.devnull
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        threading.Thread(target=cls.httpd.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        shutil.rmtree(cls.root)
        os.environ.pop("ATT_ROOT", None)

    def get(self, path):
        conn = http.client.HTTPConnection("127.0.0.1", self.httpd.server_address[1], timeout=5)
        conn.request("GET", path)
        resp = conn.getresponse()
        return resp.status, resp.read()

    def test_download(self):
        self.assertEqual(self.get("/files/invoices/a.txt"), (200, b"hello attachment"))

    def test_preview_truncates(self):
        status, body = self.get("/preview?file=invoices/a.txt")
        self.assertEqual(status, 200)
        self.assertEqual(body, b"hello attachment")

    def test_missing(self):
        self.assertEqual(self.get("/files/nope.txt")[0], 404)


if __name__ == "__main__":
    unittest.main()
