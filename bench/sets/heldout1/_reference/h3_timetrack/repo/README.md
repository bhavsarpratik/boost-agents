# tt - tiny time tracker

    python3 tt.py start fixing the login redirect
    python3 tt.py status
    python3 tt.py stop
    python3 tt.py report                 # hours per day
    python3 tt.py start --project acme fixing the login redirect
    python3 tt.py report --by note       # hours per note
    python3 tt.py report --by project    # hours per project; "(none)" for untagged
    python3 tt.py report --from 2026-11-16 --to 2026-11-20

Data lives in `$TT_HOME` (default `~/.tt`):

- `current.json` - the running timer, if any:
  `{"start": ISO, "note": str, "project": str (optional)}`
- `log.csv` - one row per finished entry, no header: `start,end,note[,project]`
  (ISO timestamps, note quoted by the csv module when it contains commas).
  The project column is appended only when set, so rows from before 0.5.0
  and untagged rows still have three columns. Readers must not assume a
  fixed column count.

`log.csv` is append-only and is read by more than this tool:

- `scripts/invoice.py` builds the Friday invoice summary. It is deliberately
  standalone (no `ttlib` import) because Dana runs it on the billing laptop
  against the synced copy of `log.csv`.
- The billing spreadsheet imports `log.csv` columns A-C every month.

Set `TT_NOW=2026-11-20T09:00:00` to pin the clock (tests use this).

    python3 -m unittest discover -s tests
