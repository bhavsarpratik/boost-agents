from notify import mailer

LARGE_EXPENSE_CENTS = 100_000  # $1,000 and up: the manager is copied


def _dollars(cents):
    return "$%d.%02d" % divmod(cents, 100)


def expense_submitted(expense, cc=None):
    """Receipt for the submitter; copies their manager on large expenses."""
    # Never use a mutable default here: a shared list would keep every
    # manager ever appended and copy them on all later receipts.
    cc = list(cc or [])
    if expense["amount_cents"] >= LARGE_EXPENSE_CENTS:
        cc.append(expense["manager_email"])
    body = "We received expense %s (%s, %s). It is now waiting for approval." % (
        expense["id"], expense["description"], _dollars(expense["amount_cents"]))
    return mailer.compose(expense["submitter_email"], "Expense %s received" % expense["id"], body, cc=cc)
