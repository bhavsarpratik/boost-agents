#!/bin/sh
# Started by the attachments systemd unit.
cd "$(dirname "$0")"
exec python3 -m attachments.server
