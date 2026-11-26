import unittest

from notify.expenses import expense_submitted

BIG = {"id": "EX-1001", "description": "Conference travel", "amount_cents": 184_000,
       "submitter_email": "ana@example.com", "manager_email": "lee.manager@example.com"}
SMALL = {"id": "EX-1002", "description": "Team lunch", "amount_cents": 4_250,
         "submitter_email": "ben@example.com", "manager_email": "kim.manager@example.com"}


class ExpenseEmailTest(unittest.TestCase):
    def test_large_expense_copies_manager(self):
        msg = expense_submitted(BIG)
        self.assertEqual(msg["to"], "ana@example.com")
        self.assertEqual(msg["cc"], ["lee.manager@example.com"])

    def test_small_expense_has_no_cc(self):
        msg = expense_submitted(SMALL)
        self.assertEqual(msg["to"], "ben@example.com")
        self.assertEqual(msg["cc"], [])

    def test_cc_does_not_leak_between_calls(self):
        expense_submitted(BIG)
        self.assertEqual(expense_submitted(SMALL)["cc"], [])
        self.assertEqual(expense_submitted(BIG)["cc"], ["lee.manager@example.com"])

    def test_body_mentions_amount(self):
        self.assertIn("$42.50", expense_submitted(SMALL)["body"])


if __name__ == "__main__":
    unittest.main()
