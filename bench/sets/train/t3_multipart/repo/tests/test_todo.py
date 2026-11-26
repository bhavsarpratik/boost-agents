import os, tempfile, unittest, io, contextlib
import todo


class TodoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".json"); self.tmp.close(); os.unlink(self.tmp.name)
        todo.DB = self.tmp.name

    def test_add_list(self):
        with contextlib.redirect_stdout(io.StringIO()):
            todo.main(["add", "x"])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            todo.main(["list"])
        self.assertIn("x", out.getvalue())


if __name__ == "__main__":
    unittest.main()
