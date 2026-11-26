#!/bin/sh
# Nightly database backup for db-01. Installed as /opt/backup/backup.sh.
set -u

BACKUP_DIR=/backups
STATE_DIR=/var/lib/nightly-backup
LOCK="$STATE_DIR/backup.lock"
LOG=/var/log/nightly-backup.log
OUT="$BACKUP_DIR/db-$(date +%F).tar.gz"

log() { echo "$(date '+%F %T') $*" >> "$LOG"; }

# Don't let two runs overlap (a slow dump once ran into the next night).
if [ -e "$LOCK" ]; then
    log "lock $LOCK present (pid $(cat "$LOCK")), another backup is running - skipping"
    exit 0
fi
echo $$ > "$LOCK"

log "starting backup -> $OUT"
if ! pg_dump --format=custom --file="$STATE_DIR/appdb.dump" appdb 2>>"$LOG"; then
    log "pg_dump failed rc=$?"
    exit 1
fi
if ! tar -czf "$OUT" -C "$STATE_DIR" appdb.dump 2>>"$LOG"; then
    log "tar failed"
    exit 1
fi
rm -f "$STATE_DIR/appdb.dump"
log "backup ok $(du -h "$OUT" | cut -f1)"
rm -f "$LOCK"
