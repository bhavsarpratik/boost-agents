# shipfeed

Nightly importer for carrier shipment feeds. Each carrier drops a CSV into
`inbox/`; `run_import.py` appends normalised rows to
`warehouse/shipments.jsonl`, which the ops dashboard reads.

    python3 run_import.py                      # import anything new in inbox/
    python3 -m unittest discover -s tests

## Feeds

Feeds live in `feeds.json`. An inbox file is matched to a feed by its
filename pattern. `date_order` records the carrier's date convention
(`MDY` or `DMY`) as given in the carrier's integration sheet.

| feed      | carrier           | live since |
|-----------|-------------------|------------|
| us_east   | Atlantic Freight  | 2025-03    |
| uk_leeds  | Pennine Logistics | 2026-11-24 |
| ie_dublin | Liffey Couriers   | 2026-11-24 |

Each carrier file is a rolling export: it contains every shipment event the
carrier touched in the last few weeks, so the first files from a new carrier
carry a backlog.

## Warehouse

`warehouse/loaded_files.txt` lists every inbox file that has been imported.
Listed files are skipped on later runs, so the cron job can re-run safely.

Row schema (one JSON object per line):

    tracking_id, feed, event ("shipped" | "returned"), ship_date (ISO),
    returned_on (ISO, returns only), origin, dest, weight_kg

The dashboard buckets rows by `ship_date` month for the monthly volume
report that goes to finance on the 1st.
