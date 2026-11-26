import json
import os
import tempfile
import unittest

from alerting import checks
from alerting.notify import notify


class NotifyTest(unittest.TestCase):
    def setUp(self):
        self.sink = os.path.join(tempfile.mkdtemp(), "sink.jsonl")
        os.environ["ALERT_SINK"] = self.sink

    def tearDown(self):
        del os.environ["ALERT_SINK"]

    def sent(self):
        if not os.path.exists(self.sink):
            return []
        with open(self.sink) as f:
            return [json.loads(line) for line in f]

    def test_plain_email(self):
        notify("a@example.com", "hi")
        self.assertEqual([r["channel"] for r in self.sent()], ["email"])

    def test_urgent_pages(self):
        notify("oncall-infra", "down", urgent=True, channel="slack")
        self.assertEqual([r["channel"] for r in self.sent()], ["slack", "pager"])

    def test_meta(self):
        notify("x", "y", runbook="https://wiki")
        self.assertEqual(self.sent()[0]["meta"], {"runbook": "https://wiki"})

    def test_disk_check(self):
        checks.check_disk("db-3", 98)
        self.assertIn("pager", [r["channel"] for r in self.sent()])


if __name__ == "__main__":
    unittest.main()
