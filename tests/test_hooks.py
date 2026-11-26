"""Behavior tests for the boost dispatcher hook and every model's review."""
import glob
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN = os.path.join(ROOT, "boost")
DISPATCH = os.path.join(PLUGIN, "hooks", "dispatch.py")
REVIEWS = sorted(glob.glob(os.path.join(PLUGIN, "models", "*", "*", "review.py")))

# Review text fingerprints of measured versions, keyed by <harness>/<model-id>. Changing a review's
# text must come with new measurements in that model's CHANGELOG.md and an updated fingerprint here.
MEASURED = {
    "codex/gpt-6.2-sol": "b2c26215ea8129176bdba1586fc13cebb73a6484903ca001fc6a09c900b4a584",  # review v4
}


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def key(path):
    return "/".join(path.split(os.sep)[-3:-1])


def transcript(items):
    f = tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False)
    for kind, extra in items:
        f.write(json.dumps({"type": "response_item", "payload": {"type": kind, **extra}}) + "\n")
    f.close()
    return f.name



class ReviewTests(unittest.TestCase):
    def test_there_is_at_least_one_review(self):
        self.assertTrue(REVIEWS)

    def test_each_review_is_measured_and_named_after_its_folder(self):
        for path in REVIEWS:
            mod = load(path, "r_" + key(path).replace("/", "_").replace(".", "_").replace("-", "_"))
            self.assertEqual(mod.MODEL_ID, os.path.basename(os.path.dirname(path)))
            self.assertIn(key(path), MEASURED, f"{key(path)}: add its measured fingerprint to MEASURED")
            self.assertEqual(hashlib.sha256(mod.REVIEW.encode()).hexdigest(), MEASURED[key(path)],
                             f"{key(path)}: review text changed; re-measure it and update CHANGELOG.md and MEASURED")
            for doc in ("README.md", "CHANGELOG.md"):
                self.assertTrue(os.path.isfile(os.path.join(os.path.dirname(path), doc)), f"{key(path)}/{doc}")


class DispatchTests(unittest.TestCase):
    def setUp(self):
        self.env = dict(os.environ)
        for k in list(os.environ):
            if k.startswith("BOOST_"):
                os.environ.pop(k)
        self.d = load(DISPATCH, "dispatch")
        self.used = transcript([("message", {"role": "user"}), ("function_call", {})])

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self.env)

    def models(self):
        return [(p.split(os.sep)[-3], p.split(os.sep)[-2]) for p in REVIEWS]

    def test_reviews_each_supported_model_once(self):
        for harness, model in self.models():
            out = self.d.decide({"model": model, "stop_hook_active": False, "transcript_path": self.used}, harness)
            self.assertEqual(out["decision"], "block")
            review = load(os.path.join(PLUGIN, "models", harness, model, "review.py"), "x").REVIEW
            self.assertEqual(out["reason"], review)
            self.assertIsNone(self.d.decide({"model": model, "stop_hook_active": True, "transcript_path": self.used}, harness))

    def test_other_models_are_left_alone(self):
        for other in ("gpt-6.1-terra", "claude-opus-5-5", "", None, 42, "../codex/gpt-6.2-sol", "gpt-6.2-sol/../x"):
            self.assertIsNone(self.d.decide({"model": other, "transcript_path": self.used}, "codex"), repr(other))

    def test_model_is_scoped_to_its_harness(self):
        for harness, model in self.models():
            for other in ("claude", "cursor"):
                if other != harness:
                    self.assertIsNone(self.d.decide({"model": model, "transcript_path": self.used}, other))

    def test_aliases(self):
        harness, model = self.models()[0]
        ev = {"model": "my-deployment", "transcript_path": self.used}
        self.assertIsNone(self.d.decide(ev, harness))
        os.environ["BOOST_MODEL_ALIASES"] = f"other=x, my-deployment={model}"
        self.assertIsNotNone(self.d.decide(ev, harness))

    def test_disable_switches(self):
        harness, model = self.models()[0]
        ev = {"model": model, "transcript_path": self.used}
        os.environ["BOOST_DISABLE_MODELS"] = f"something-else, {model}"
        self.assertIsNone(self.d.decide(ev, harness))
        os.environ.pop("BOOST_DISABLE_MODELS")
        os.environ["BOOST_REVIEW"] = "0"
        self.assertIsNone(self.d.decide(ev, harness))

    def test_tool_free_turns_are_not_reviewed(self):
        harness, model = self.models()[0]
        t = transcript([("message", {"role": "user"}), ("function_call", {}), ("message", {"role": "user"}),
                        ("message", {"role": "assistant"})])
        self.assertIsNone(self.d.decide({"model": model, "transcript_path": t}, harness))
        self.assertIsNotNone(self.d.decide({"model": model, "transcript_path": "/nonexistent/t.jsonl"}, harness))

    def test_broken_review_never_fails_the_turn(self):
        harness, model = self.models()[0]
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "hooks"))
            os.makedirs(os.path.join(root, "models", harness, model))
            with open(os.path.join(root, "hooks", "dispatch.py"), "w") as f, open(DISPATCH) as src:
                f.write(src.read())
            with open(os.path.join(root, "models", harness, model, "review.py"), "w") as f:
                f.write("raise RuntimeError('broken')\n")
            p = subprocess.run([sys.executable, os.path.join(root, "hooks", "dispatch.py"), "--harness", harness],
                               input=json.dumps({"model": model}), capture_output=True, text=True, env={"PATH": os.environ["PATH"]})
        self.assertEqual((p.returncode, p.stdout), (0, ""))

    def test_cli_contract(self):
        """Reads the event on stdin, prints the decision JSON, and never fails on bad input."""
        harness, model = self.models()[0]
        env = {"PATH": os.environ["PATH"]}
        run = lambda text: subprocess.run([sys.executable, DISPATCH, "--harness", harness], input=text,
                                          capture_output=True, text=True, env=env)
        p = run(json.dumps({"model": model, "stop_hook_active": False, "transcript_path": None}))
        self.assertEqual(p.returncode, 0)
        self.assertEqual(json.loads(p.stdout)["decision"], "block")
        for bad in (json.dumps({"model": "other"}), "not json", "[]", ""):
            p = run(bad)
            self.assertEqual((p.returncode, p.stdout), (0, ""), bad)


if __name__ == "__main__":
    unittest.main()
