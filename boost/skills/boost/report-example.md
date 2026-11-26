# Example final report

Request: "Customers say they sometimes get the invoice email twice. Fix it."

## Compressed (what to avoid)

> Fixed duplicate sends: added idempotency key in `mailer/send.py`, guarded
> retry in `jobs/invoice.py`. Tests pass (`pytest -q`, 48 passed).

Every line is true, and the reader still has to ask: why did it happen, is
it really gone, were customers affected, and do I need to do anything?

## Complete report (what to write)

> Duplicate invoice emails are fixed in the code; nothing is deployed or
> committed yet.
>
> **Why it happened.** The invoice job retries when the mail provider is slow
> to answer. The provider had already accepted the first attempt, so the
> retry sent a second copy. It only happens when a send takes longer than the
> 10-second job timeout, which is why it looked random.
>
> **What I changed.**
> - `mailer/send.py`: every send now carries an idempotency key built from
>   the invoice ID, so the provider drops a repeat of the same invoice.
> - `jobs/invoice.py`: the retry reuses the original key instead of creating
>   a new one.
> - Added `test_retry_after_timeout_sends_once`, which simulates a slow
>   provider and fails on the old code.
>
> **What this means for you.**
> - Customers who already got two emails were not charged twice; billing
>   reads a different table. If support wants a list, the duplicates are the
>   rows in `mail_log` with the same invoice ID and two provider IDs. I did
>   not query production.
> - Your note said it happens "after big batches". The real trigger is
>   provider latency, so it can also happen with a single invoice on a slow
>   day.
>
> **How sure I am.** The new test fails before the fix and passes after; the
> full suite passes (48 tests). I could not test against the real provider,
> so the claim that it honors the key rests on its docs. One send in staging
> with a forced timeout would confirm it.

Each extra line carries a fact, a cause, a consequence, or a limit on
confidence. That is what makes it longer, not padding.
