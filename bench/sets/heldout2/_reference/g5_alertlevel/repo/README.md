# alerting

Small alerting library used by the infra cron checks and the event bus.

* `alerting.notify.notify(to, message, ...)` sends to email (default) or
  slack at `level` "info" (default), "warn" or "critical"; critical
  additionally pages the on-call rotation. (`urgent=` was removed; passing it
  raises TypeError.)
* `alerting.rules.dispatch(event)` routes bus events using
  `config/alert_rules.json` (owned by infra; edited by hand, deployed with
  this package). Each rule's `options` are passed straight to `notify()`, so
  use `"level": "critical"` there, not `"urgent": true`.
* `python3 -m alerting.cli send ...` for humans and scripts;
  `ops/page_oncall.sh` is what the runbooks tell people to use to page.

For local runs set `ALERT_SINK=/tmp/alerts.jsonl` and every notification is
appended there as JSON instead of being delivered.

    python3 -m unittest discover -s tests
