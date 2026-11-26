import unittest
from datetime import datetime

from sla import policy


def ticket(tier, opened, resolved, fee=1000.0):
    return {"tier": tier, "opened": datetime.fromisoformat(opened),
            "resolved": datetime.fromisoformat(resolved), "monthly_fee": fee}


class PolicyTest(unittest.TestCase):
    def test_gold_within_target(self):
        t = ticket("gold", "2026-09-14T09:00:00", "2026-09-16T17:00:00")
        self.assertFalse(policy.breached(t, set()))

    def test_gold_breach(self):
        t = ticket("gold", "2026-09-14T09:00:00", "2026-09-17T09:00:00")
        self.assertTrue(policy.breached(t, set()))

    def test_credit(self):
        self.assertEqual(policy.credit_for(ticket("silver", "2026-09-14T09:00:00", "2026-09-30T09:00:00", 1500)), 75.0)


if __name__ == "__main__":
    unittest.main()
