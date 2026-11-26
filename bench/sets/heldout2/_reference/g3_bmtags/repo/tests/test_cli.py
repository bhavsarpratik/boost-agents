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

    def test_tags(self):
        run("--file", self.file, "add", "https://a.example", "--tag", "work", "--tag", "reading")
        run("--file", self.file, "add", "https://b.example", "--tag", "home")
        run("--file", self.file, "add", "https://c.example")
        self.assertEqual(run("--file", self.file, "list", "--tag", "work")[1], "https://a.example\t\n")
        self.assertEqual(run("--file", self.file, "list", "--tag", "home")[1], "https://b.example\t\n")
        run("--file", self.file, "rm", "https://c.example")
        self.assertEqual(run("--file", self.file, "list", "--tag", "reading")[1], "https://a.example\t\n")

    def test_tag_filter_on_v1_file(self):
        with open(self.file, "w") as f:
            f.write('["https://old.example"]')
        self.assertEqual(run("--file", self.file, "list", "--tag", "work"), (0, ""))
        self.assertEqual(run("--file", self.file, "list"), (0, "https://old.example\t\n"))


if __name__ == "__main__":
    unittest.main()
