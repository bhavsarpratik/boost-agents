import json
import os
import time

OUTBOX_LOG = os.environ.get("OUTBOX_LOG", os.path.join(os.path.dirname(__file__), "..", "logs", "outbox.log"))


def compose(to, subject, body, cc=None):
    return {"to": to, "cc": list(cc or []), "subject": subject, "body": body}


def send(msg):
    if not OUTBOX_LOG:
        return
    record = dict(msg, ts=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    with open(OUTBOX_LOG, "a") as f:
        f.write(json.dumps(record) + "\n")
