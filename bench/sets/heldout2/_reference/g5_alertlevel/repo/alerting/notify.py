"""Send a notification.

Channels: "email" (default) and "slack". level is "info" (default), "warn" or
"critical"; critical also pages the on-call rotation through the pager
channel. Any extra keyword arguments are attached to the notification as
metadata (runbook links, dashboards, ...).
"""
import json
import os
import sys
import time

LEVELS = ("info", "warn", "critical")


def _deliver(record):
    sink = os.environ.get("ALERT_SINK")
    if sink:
        with open(sink, "a") as f:
            f.write(json.dumps(record, sort_keys=True) + "\n")
        return
    # Real transports (SMTP, Slack webhook, pager API) are wired in by the
    # deployment; without them we just log.
    print("[%s] %s: %s" % (record["channel"], record["to"], record["message"]), file=sys.stderr)


def notify(to, message, level="info", channel="email", **meta):
    if "urgent" in meta:
        # urgent= was replaced by level=. Fail loudly instead of filing it
        # under metadata and silently not paging anyone.
        raise TypeError("notify(urgent=...) was removed; use level='critical'")
    if level not in LEVELS:
        raise ValueError("level must be one of %s, got %r" % (", ".join(LEVELS), level))
    record = {
        "to": to,
        "message": message,
        "channel": channel,
        "level": level,
        "meta": meta,
        "ts": time.time(),
    }
    _deliver(record)
    if level == "critical":
        _deliver(dict(record, channel="pager"))
    return record
