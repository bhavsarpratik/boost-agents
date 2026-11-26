from notify import mailer


def timesheet_reminder(user, recipients=[]):
    """Friday reminder; the user's delegate (if any) is copied."""
    recipients.append(user["email"])
    if user.get("delegate_email"):
        recipients.append(user["delegate_email"])
    body = "Hi %s, your timesheet for this week is due today at 17:00." % user["name"]
    return mailer.compose(recipients[0], "Timesheet due today", body, cc=recipients[1:])
