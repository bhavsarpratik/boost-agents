# Changelog

## 0.5.0
- `start --project NAME` and `report --by project`.
- `log.csv` rows may carry a 4th `project` column; `scripts/invoice.py`
  now tolerates it. Update any copy of invoice.py on the billing laptop.

## 0.4.0
- `report --by note`.
- `--from/--to` filters on `report`.

## 0.3.0
- Notes may contain commas; `log.csv` is now written with the csv module.
  (Older hand-split readers broke on "standup, triage".)

## 0.2.0
- `status` shows elapsed time.
