"""Cron checks (run every 5 minutes from infra-cron)."""
from alerting.notify import notify


def check_disk(host, pct):
    if pct >= 90:
        notify("oncall-infra", "%s: disk %d%% full" % (host, pct), urgent=pct >= 97, channel="slack")


def check_cert(host, days_left):
    if days_left <= 14:
        notify("infra@example.com", "%s: TLS cert expires in %d days" % (host, days_left),
               urgent=days_left <= 2)


def nightly_digest(lines):
    notify("infra@example.com", "Nightly digest\n" + "\n".join(lines))
