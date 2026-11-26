# helpdesk-web

Agent-facing helpdesk UI. Python stdlib server + a static front end.

    python3 -m app.server                 # http://127.0.0.1:8080
    python3 -m unittest discover -s tests

## Configuration

Settings are read from `config/app.ini` and can be overridden per host
with `APP_*` environment variables (see `app/config.py`). In production the
systemd unit loads `/etc/helpdesk/app.env`; `deploy/install.sh` seeds that
file from `deploy/app.env` on first install.

## Sessions

Sessions are stored server-side in `var/sessions.json` and identified by the
`hd_session` cookie. A session expires after `session.ttl_minutes` without
activity. `scripts/purge_sessions.py` runs from cron every 10 minutes and
drops expired sessions from the store.
