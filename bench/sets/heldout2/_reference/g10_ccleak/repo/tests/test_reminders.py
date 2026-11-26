import unittest

from notify.reminders import timesheet_reminder


class ReminderTest(unittest.TestCase):
    def test_reminder_copies_delegate(self):
        msg = timesheet_reminder({"name": "Cy", "email": "cy@example.com", "delegate_email": "dana@example.com"})
        self.assertEqual(msg["to"], "cy@example.com")
        self.assertEqual(msg["cc"], ["dana@example.com"])

    def test_reminders_do_not_leak_between_users(self):
        timesheet_reminder({"name": "Ana", "email": "ana@example.com"})
        msg = timesheet_reminder({"name": "Ben", "email": "ben@example.com"})
        self.assertEqual((msg["to"], msg["cc"]), ("ben@example.com", []))


if __name__ == "__main__":
    unittest.main()
