import contextlib
import io
import os
import tempfile
import unittest

import bm


def run(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = bm.main(list(argv))
    return code, out.getvalue()


class CliTest(unittest.TestCase):
    def setUp(self):
        self.file = os.path.join(tempfile.mkdtemp(), "bm.json")

    def test_add_and_list(self):
        self.assertEqual(run("--file", self.file, "add", "https://a.example", "--title", "A")[0], 0)
        self.assertEqual(run("--file", self.file, "list"), (0, "https://a.example\tA\n"))

    def test_rm(self):
        run("--file", self.file, "add", "https://a.example")
        run("--file", self.file, "add", "https://b.example")
        run("--file", self.file, "rm", "https://a.example")
        self.assertEqual(run("--file", self.file, "list")[1], "https://b.example\t\n")


if __name__ == "__main__":
    unittest.main()
