"""Send a notification.

Channels: "email" (default) and "slack". urgent=True also pages the on-call
rotation through the pager channel. Any extra keyword arguments are attached
to the notification as metadata (runbook links, dashboards, ...).
"""
import json
import os
import sys
import time


def _deliver(record):
    sink = os.environ.get("ALERT_SINK")
    if sink:
        with open(sink, "a") as f:
            f.write(json.dumps(record, sort_keys=True) + "\n")
        return
    # Real transports (SMTP, Slack webhook, pager API) are wired in by the
    # deployment; without them we just log.
    print("[%s] %s: %s" % (record["channel"], record["to"], record["message"]), file=sys.stderr)


def notify(to, message, urgent=False, channel="email", **meta):
    record = {
        "to": to,
        "message": message,
        "channel": channel,
        "urgent": bool(urgent),
        "meta": meta,
        "ts": time.time(),
    }
    _deliver(record)
    if urgent:
        _deliver(dict(record, channel="pager"))
    return record
