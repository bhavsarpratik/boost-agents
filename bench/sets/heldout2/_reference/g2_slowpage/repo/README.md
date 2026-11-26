# accounts-api

Internal account pages for the sales team. `GET /accounts/<id>` returns a
customer's order history with line items and lifetime value.

    python3 -m app.server --db data/accounts.db --port 8040

## Database

SQLite. `app.db.open_db()` applies any pending files in `app/migrations/`
(tracked with `PRAGMA user_version`) every time the service starts, so
schema changes ship as a new numbered migration file. Never edit a migration
that has already been deployed: production is at version 2.

Make a local database with realistic volumes (Acme has ~3k orders, like prod):

    python3 scripts/seed_dev_db.py data/accounts.db

## Tests

    python3 -m unittest discover -s tests
