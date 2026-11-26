import unittest

from notify.reminders import timesheet_reminder


class ReminderTest(unittest.TestCase):
    def test_reminder_copies_delegate(self):
        msg = timesheet_reminder({"name": "Cy", "email": "cy@example.com", "delegate_email": "dana@example.com"})
        self.assertEqual(msg["to"], "cy@example.com")
        self.assertEqual(msg["cc"], ["dana@example.com"])


if __name__ == "__main__":
    unittest.main()
