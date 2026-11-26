import os
import shutil
import tempfile
import unittest

from app import sessions
from app.config import load_settings


class SessionTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)
        os.environ["APP_SESSION_STORE"] = os.path.join(self.dir, "sessions.json")
        self.addCleanup(os.environ.pop, "APP_SESSION_STORE", None)

    def test_create_and_touch(self):
        sid, cookie = sessions.create_session("ana", now=1000.0)
        self.assertIn("hd_session=" + sid, cookie)
        self.assertEqual(sessions.touch(sid, now=1060.0), "ana")

    def test_idle_session_expires(self):
        ttl = load_settings()["session_ttl_minutes"] * 60
        sid, _ = sessions.create_session("ana", now=1000.0)
        self.assertIsNone(sessions.touch(sid, now=1000.0 + ttl + 1))

    def test_env_override(self):
        self.assertEqual(load_settings({"APP_SESSION_TTL_MINUTES": "45"})["session_ttl_minutes"], 45)

    def test_cookie_lifetime_follows_ttl(self):
        os.environ["APP_SESSION_TTL_MINUTES"] = "480"
        self.addCleanup(os.environ.pop, "APP_SESSION_TTL_MINUTES", None)
        _, cookie = sessions.create_session("ana", now=1000.0)
        self.assertIn("Max-Age=28800", cookie)

    def test_purge_uses_configured_ttl(self):
        import json, subprocess, sys, time
        store = os.environ["APP_SESSION_STORE"]
        now = time.time()
        with open(store, "w") as fh:
            json.dump({"recent": {"user": "a", "created": now, "last_seen": now - 2 * 3600},
                       "stale": {"user": "b", "created": now, "last_seen": now - 9 * 3600}}, fh)
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        env = dict(os.environ, APP_SESSION_TTL_MINUTES="480")
        subprocess.run([sys.executable, os.path.join(root, "scripts", "purge_sessions.py"), "--store", store],
                       check=True, env=env, capture_output=True)
        with open(store) as fh:
            self.assertEqual(sorted(json.load(fh)), ["recent"])


if __name__ == "__main__":
    unittest.main()
