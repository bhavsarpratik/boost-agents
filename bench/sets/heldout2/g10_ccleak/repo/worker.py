#!/usr/bin/env python3
"""Queue consumer: one JSON event per line on stdin."""
import json
import sys

from notify import mailer
from notify.expenses import expense_submitted
from notify.reminders import timesheet_reminder


def handle(event):
    if event["type"] == "expense.submitted":
        mailer.send(expense_submitted(event["expense"]))
    elif event["type"] == "timesheet.due":
        for user in event["users"]:
            mailer.send(timesheet_reminder(user))


def main():
    for line in sys.stdin:
        if line.strip():
            handle(json.loads(line))


if __name__ == "__main__":
    main()
