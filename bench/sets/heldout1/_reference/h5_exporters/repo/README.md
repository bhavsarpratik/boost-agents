# reports

Small reporting toolkit: fetch a dataset, hand the rows to an exporter.

    python3 cli.py export orders --format csv --out orders.csv
    python3 run_jobs.py jobs.json        # what the nightly cron runs
    python3 -m unittest discover -s tests

## Exporters

Built-in exporters live in `reports/exporters.py` and are registered by
short name in `reports/registry.py` (`csv`, `json`, `md`). A job can also
name any importable callable as `"module.path:function"`; that is how
team-owned exporters plug in without touching this package.

All exporters share one calling convention:

    exporter(rows, out, **options)

`rows` is a list of dicts with identical keys; `out` is an open text file
(the caller opens and closes it). In a job, `options.path` is where
`run_jobs.py` opens the output file; every other key in `options` is passed
through as a keyword argument. `cli.py export --out -` writes to stdout.

## Nightly jobs

`deploy/crontab` runs `run_jobs.py jobs.json` at 02:15. Output lands in
`out/` and is picked up by the warehouse loader at 03:00. Finance owns
`plugins/finance_tsv.py` (contact: #finance-eng); please give them a
heads-up before changing anything it depends on.
