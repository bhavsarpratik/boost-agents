# authsvc

Account service: password reset and team invites.

* `authsvc.reset.request_reset(conn, email)` emails a reset link
  (`/reset?token=...`) valid for one hour.
* `authsvc.reset.reset_password(conn, token, new_password)` completes it.
* `authsvc.invites.create_invite(conn, email)` emails a join link
  (`/join?invite=...`); `accept_invite` creates the account.

`data/auth.db` is a sanitized snapshot of production (passwords and emails
replaced) used for local testing; `authsvc.db.open_db()` creates any missing
tables on startup.

    python3 -m unittest discover -s tests
