#!/bin/sh
# Install/upgrade helpdesk-web on a host. Run as root from the repo checkout.
set -eu
install -d /opt/helpdesk /etc/helpdesk /var/lib/helpdesk
cp -R app config static scripts /opt/helpdesk/
# Seed host overrides on first install only; never clobber a host's edits.
cp -n deploy/app.env /etc/helpdesk/app.env || true
cat > /etc/systemd/system/helpdesk.service <<'UNIT'
[Unit]
Description=helpdesk web
After=network.target

[Service]
WorkingDirectory=/opt/helpdesk
EnvironmentFile=/etc/helpdesk/app.env
ExecStart=/usr/bin/python3 -m app.server
User=helpdesk
Restart=on-failure

[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl restart helpdesk
