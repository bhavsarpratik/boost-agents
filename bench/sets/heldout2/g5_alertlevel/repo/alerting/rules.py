"""Route event-bus events to notifications using config/alert_rules.json."""
import json
import os

from alerting.notify import notify

DEFAULT_RULES = os.path.join(os.path.dirname(__file__), "..", "config", "alert_rules.json")


def load_rules(path=None):
    with open(path or os.environ.get("ALERT_RULES") or DEFAULT_RULES) as f:
        return json.load(f)


def dispatch(event, rules=None):
    """Send every notification whose rule matches event["type"]. Returns the count."""
    rules = load_rules() if rules is None else rules
    sent = 0
    for rule in rules:
        if rule["event"] != event["type"]:
            continue
        notify(rule["to"], rule["message"].format(**event), **rule.get("options", {}))
        sent += 1
    return sent
