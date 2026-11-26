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


if __name__ == "__main__":
    unittest.main()
