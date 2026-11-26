#!/bin/sh
# Keep one week of nightly archives. Installed as /opt/backup/prune.sh.
LOG=/var/log/nightly-backup.log
find /backups -maxdepth 1 -name 'db-*.tar.gz' -mtime +7 | sort | while read -r f; do
    rm -f "$f" && echo "$(date '+%F %T') prune: removed $f" >> "$LOG"
done
