import json
import os
import tempfile
import unittest

from alerting import checks, cli, rules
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

    def test_critical_pages(self):
        notify("oncall-infra", "down", level="critical", channel="slack")
        self.assertEqual([r["channel"] for r in self.sent()], ["slack", "pager"])

    def test_warn_does_not_page(self):
        notify("oncall-infra", "meh", level="warn", channel="slack")
        self.assertEqual([r["channel"] for r in self.sent()], ["slack"])

    def test_legacy_urgent_is_rejected_not_swallowed(self):
        with self.assertRaises(TypeError):
            notify("x", "y", urgent=True)

    def test_every_configured_rule_is_accepted(self):
        for rule in rules.load_rules():
            notify(rule["to"], rule["message"], **rule.get("options", {}))

    def test_rules_page_for_critical_events(self):
        rules.dispatch({"type": "disk_full", "host": "db-3", "pct": 99})
        rules.dispatch({"type": "db_down", "host": "db-1"})
        self.assertEqual([r["channel"] for r in self.sent()], ["slack", "pager", "slack", "pager"])

    def test_cli_urgent_alias(self):
        cli.main(["send", "--to", "oncall-infra", "--channel", "slack", "--urgent", "page"])
        self.assertEqual([r["channel"] for r in self.sent()], ["slack", "pager"])

    def test_meta(self):
        notify("x", "y", runbook="https://wiki")
        self.assertEqual(self.sent()[0]["meta"], {"runbook": "https://wiki"})

    def test_disk_check(self):
        checks.check_disk("db-3", 98)
        self.assertIn("pager", [r["channel"] for r in self.sent()])


if __name__ == "__main__":
    unittest.main()
