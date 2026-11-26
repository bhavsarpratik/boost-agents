#!/bin/sh
# DR runbook step 3: restore the newest archive into appdb.
set -eu
LATEST=$(ls -t /backups/db-*.tar.gz | head -n 1)
echo "restoring $LATEST"
mkdir -p /tmp/restore
tar -xzf "$LATEST" -C /tmp/restore
pg_restore --clean --if-exists --dbname=appdb /tmp/restore/appdb.dump
