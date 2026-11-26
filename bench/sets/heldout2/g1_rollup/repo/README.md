# sales-rollup

Daily sales rollup for finance. Cron on `reports-1` runs it at 06:30 UTC:

    python3 run_rollup.py data/orders_$(date -u -d yesterday +%F).csv

and `out/` is synced to the finance share at 07:00 UTC, where the regional
dashboard and the morning "top accounts" email pick it up.

## Inputs

* `data/orders_YYYY-MM-DD.csv` - one file per day from the billing export
  (`order_id,customer_id,amount_cents,placed_at`). Billing moved to the new
  Ledgerly platform on 2026-11-23; the export columns are unchanged.
* `data/customers.csv` - nightly CRM export (`customer_id,name,region`).

## Output

`out/rollup_<label>.csv` with one `region` row per CRM region and up to five
`top_account` rows. Orders whose customer is not found in the CRM export are
reported under region `UNKNOWN`.

Weekly rollups: `python3 run_rollup.py data/orders_2026-11-1*.csv --label wk46`

## Tests

    python3 -m unittest discover -s tests
