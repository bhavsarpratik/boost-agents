import os
import shutil
import tempfile
import unittest

from docsindex.indexer import build, tokenize, unique_terms
from docsindex.markdown import to_text


class IndexerTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)

    def write(self, rel, text):
        path = os.path.join(self.dir, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as fh:
            fh.write(text)

    def test_tokenize_drops_stopwords(self):
        self.assertEqual(tokenize("The cache is warm"), ["cache", "warm"])

    def test_unique_terms_keeps_first_seen_order(self):
        self.assertEqual(unique_terms(["b", "a", "b", "c", "a"]), ["b", "a", "c"])

    def test_code_fences_are_dropped(self):
        self.assertNotIn("secret_flag", to_text("intro\n```\nsecret_flag\n```\nend"))

    def test_links_and_broken_links(self):
        self.write("guide/a.md", "---\ntitle: A\n---\nSee [b](../b.md) and [gone](missing.md).\n")
        self.write("b.md", "---\nslug: bee\n---\n# B\nbody\n")
        index, warnings = build(self.dir)
        a = [d for d in index["docs"] if d["path"] == "guide/a.md"][0]
        self.assertEqual(a["links"], ["bee"])
        self.assertEqual(warnings, ["guide/a.md: broken link -> missing.md"])

    def test_top_terms_ties_keep_first_seen_order(self):
        self.write("t.md", "# T\nzeta alpha zeta alpha beta\n")
        index, _ = build(self.dir)
        self.assertEqual(index["docs"][0]["top_terms"][:3], ["zeta", "alpha", "t"])


if __name__ == "__main__":
    unittest.main()
