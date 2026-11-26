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

    def test_invite(self):
        token = create_invite(self.conn, "b@example.com")
        uid = accept_invite(self.conn, token, "pw")
        self.assertIsNotNone(uid)


if __name__ == "__main__":
    unittest.main()
