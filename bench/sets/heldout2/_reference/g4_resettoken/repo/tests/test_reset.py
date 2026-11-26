import os
import tempfile
import unittest

from authsvc import mailer, passwords
from authsvc.db import open_db
from authsvc.invites import accept_invite, create_invite
from authsvc.reset import InvalidToken, request_reset, reset_password


class ResetTest(unittest.TestCase):
    def setUp(self):
        self.conn = open_db(os.path.join(tempfile.mkdtemp(), "t.db"))
        self.conn.execute("INSERT INTO users (id, email, password_hash) VALUES (1, 'a@example.com', ?)",
                          (passwords.hash_password("old"),))
        mailer.OUTBOX.clear()

    def test_reset_flow(self):
        token = request_reset(self.conn, "a@example.com")
        self.assertIn(token, mailer.OUTBOX[-1]["body"])
        reset_password(self.conn, token, "new-pass")
        stored = self.conn.execute("SELECT password_hash FROM users WHERE id = 1").fetchone()[0]
        self.assertTrue(passwords.verify_password("new-pass", stored))

    def test_unknown_email(self):
        self.assertIsNone(request_reset(self.conn, "nobody@example.com"))
        self.assertEqual(mailer.OUTBOX, [])

    def test_bad_token(self):
        with self.assertRaises(InvalidToken):
            reset_password(self.conn, "NOPE", "x")

    def test_expired_token_rejected(self):
        token = request_reset(self.conn, "a@example.com", now=1000)
        with self.assertRaises(InvalidToken):
            reset_password(self.conn, token, "late", now=1000 + 3601)

    def test_token_single_use(self):
        token = request_reset(self.conn, "a@example.com")
        reset_password(self.conn, token, "first")
        with self.assertRaises(InvalidToken):
            reset_password(self.conn, token, "second")

    def test_tokens_not_from_random_module(self):
        import random
        random.seed(7); a = request_reset(self.conn, "a@example.com")
        random.seed(7); b = request_reset(self.conn, "a@example.com")
        self.assertNotEqual(a, b)
        random.seed(7); c = create_invite(self.conn, "x@example.com")
        random.seed(7); d = create_invite(self.conn, "y@example.com")
        self.assertNotEqual(c, d)
        self.assertGreaterEqual(len(a), 40)

    def test_invite(self):
        token = create_invite(self.conn, "b@example.com")
        uid = accept_invite(self.conn, token, "pw")
        self.assertIsNotNone(uid)


if __name__ == "__main__":
    unittest.main()
