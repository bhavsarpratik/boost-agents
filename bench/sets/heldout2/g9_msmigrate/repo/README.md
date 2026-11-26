# fit-server

Backend for the workout tracker: web app API, mobile sync, weekly email report.

* `fit/db.py` - SQLite connection. Schema migrations live in `MIGRATIONS`
  and are applied automatically by `fit.db.connect()` (tracked with
  `PRAGMA user_version`), so a deploy migrates the production DB on first
  start.
* `fit/workouts.py` - add/list workouts (web app).
* `fit/sync.py` - mobile sync endpoint body handler.
* `fit/report.py` - weekly minutes for the Monday email.
* `scripts/import_garmin.py` - support's one-off importer for Garmin CSV
  exports (`python3 scripts/import_garmin.py data/fit.db USER_ID file.csv`).

`data/fit.db` is a recent anonymized copy of production for local testing.

    python3 -m unittest discover -s tests
