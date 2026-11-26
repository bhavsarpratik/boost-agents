# expense-notify

Email notifications for the expenses app.

`worker.py` is a long-running consumer (systemd `expense-notify.service`,
restarted on deploy): it reads events from the queue as JSON lines on stdin
and sends receipts and reminders. Delivery goes through `notify.mailer.send`,
which appends to `logs/outbox.log`; the SMTP relay tails that file.

* `expense.submitted` -> receipt to the submitter; managers are copied on
  expenses of $1,000 or more.
* `timesheet.due` (Fridays 09:00) -> reminder to each user, copying their
  delegate if they have one.

    python3 -m unittest discover -s tests
