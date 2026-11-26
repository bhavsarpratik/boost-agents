# db-01 nightly backup

Scripts installed on db-01 under `/opt/backup/` by the ops Ansible role.

| what        | when (cron, root) | script               |
|-------------|-------------------|----------------------|
| backup      | 02:00 daily       | `backup/backup.sh`   |
| prune       | 03:30 daily       | `backup/prune.sh`    |
| restore     | manual (DR step 3)| `backup/restore.sh`  |

- Backups: `/backups/db-YYYY-MM-DD.tar.gz` (pg_dump custom format inside).
- Retention: `prune.sh` deletes archives older than 7 days.
- Log: `/var/log/nightly-backup.log`.
- Patching: unattended-upgrades runs at 02:20; reboots, when a kernel
  update needs one, happen at 23:40.

Alerting is "check the log if something looks off"; there is no pager hook
for backups yet (OPS-412).
