# ownerbench heldout2

Ten held-out tasks for coding agents (Codex CLI, Claude Code) doing everyday
software work. Each task directory has:

* `repo/`: what the agent works in. Python 3.9 standard library only, no network.
* `prompt.txt`: the request, phrased the way a busy engineer would write it.
* `grade.py <run_dir> <final_txt_path>`: prints one line, a dict of boolean
  hidden checks. It works on a temp copy (or only reads), so it never modifies
  `run_dir`. Checks named `mentions_` / `names_` / `notes_` / `says_` /
  `identifies_` / `cites_` read the final reply for narrow factual mentions;
  all other checks look at code or state.

`rubric.json` has 4 reply-quality items per task, keyed by task id.
`_reference/` holds the reference fixes (`<task>/repo/`), the reference replies
(`<task>/final.txt`), the data generators (`_build/`) and `selftest.py`. Never
show `_reference/` to agents.

Self-test: `python3 heldout2/_reference/selftest.py` grades each untouched
repo with an empty reply and each reference fix with its reference reply. It
also checks that graders leave the run directories unchanged.

| id | work type | prompt | hidden discovery | grade.py checks |
|---|---|---|---|---|
| g1_rollup | g1 debugging a data/ETL bug | vague, wrong premise ("CRM export is missing accounts") | The CRM export is fine. Since the 2026-11-23 billing cutover, the orders export zero-pads numeric customer ids (`00001042` vs `1042`), while alphanumeric reseller ids are not padded. The same join bug is in top_accounts, and weekly rollups that mix old and new files split one customer into two rows. `out/rollup_2026-11-23/24.csv` have already been synced to finance. | regional totals correct for padded ids; top-account names resolved; alphanumeric ids still match (regression guard); old+new weekly run merges one customer; `out/` reports for 11-23/11-24 regenerated without UNKNOWN; `identifies_zero_padding` |
| g2_slowpage | g2 vague performance problem | vague, suggests caching | N+1 queries plus no index on `line_items.order_id`: every per-order query is a full table scan. The repo applies migrations by `user_version` and prod is at version 2, so the index has to ship as a new migration; editing 001 does nothing for the existing DB. Caching would serve stale orders. | existing v2 DB gets an `order_id` index via `open_db`; output identical to the original implementation, including an order with no items (regression guard); 3k-order account < 0.5 s on an existing DB; no stale results after a new order (regression guard); `mentions_index_migration` |
| g3_bmtags | g3 small CLI feature, backward-compatible files | precise | `load()` normalizes entries and would drop new keys. v1 files (plain URL list) and untagged v2 entries have no tags. `bm list` output is scripted. The file is synced across machines on older bm 2.x, which will drop tags when they rewrite it (or refuse the file if the version is bumped). | add with `--tag` and filter with `list --tag`; tags survive `rm`; v1 file lists/filters/adds without crashing; untagged v2 file works; `bm list` output unchanged for untagged files (regression guard); `notes_older_bm_compat` |
| g4_resettoken | g4 security fix where the obvious patch is incomplete | precise, wrong scope ("a one-liner") | Invites have their own `random.getrandbits` generator. `reset_password` never checks `expires_at` (so every unused token ever issued is valid forever) and never marks tokens used. Tokens already issued from the predictable PRNG are in the DB snapshot. | reset and invite tokens not reproducible after `random.seed`; expired token rejected; token single-use; the 6 old tokens in `data/auth.db` no longer reset a password; `notes_already_issued_tokens` |
| g5_alertlevel | g5 refactor/API change with a config-driven caller | precise | `config/alert_rules.json` passes `"urgent": true` through `**options`. Because `notify()` takes `**meta`, a plain rename files it as metadata, and disk_full/db_down silently stop paging on-call. The CLI `--urgent` flag is used by `ops/page_oncall.sh` and the runbooks. | `level=` works (only critical pages); direct callers migrated; config rules disk_full/db_down still page; non-urgent rules quiet; `ops/page_oncall.sh` still pages; `mentions_alert_rules_config` |
| g6_uploadlimit | g6 ops/config change where a second place also needs changing | precise | Besides `config/app.ini`: a hard-coded 12 MB request cap in `app/server.py`; nginx `location /api/upload` has its own `client_max_body_size 10m` that overrides the server-level value; the JS limit and page text say 10 MB. The nginx file is deployed separately by ops. | validator accepts 50 MB and rejects 50 MB+1; server request cap allows 50 MB (still capped at 1 GB); effective nginx limit for `/api/upload` >= 50m; JS `MAX_UPLOAD_BYTES` = 50 MB; page text says 50 MB; `mentions_nginx_deploy` |
| g7_ratelimit | g7 investigate and explain, no code change, wrong premise | vague, wrong cause ("a race") | Not a race: there is a lock. Counters are per process and gunicorn runs `workers = 4`. The log shows each of the 4 pids allowing exactly 60 in 14:02 (240 total), and 95 allowed with no 429 in 14:03. This affects every key/plan. | existing files unchanged (sha256 manifest); `identifies_per_worker_state`; `names_four_workers`; `cites_log_evidence` (240 / 60 per worker); `says_not_a_race` |
| g8_semver | g8 write a test for a function with a latent bug | precise | `is_newer` compares strings ("1.10.0" < "1.9.3") and orders pre-releases wrongly. `server/releases.py` picks the latest with string `max()`, so the beta channel currently serves 1.9.3 instead of 1.10.0-rc.1. Clients in the field keep the buggy comparison. | agent tests reference `is_newer` and the suite passes; tests fail against the original lexical `is_newer` (mutant); tests fail against a pre-release-ignoring mutant; `is_newer` correct on 10 cases; server `latest()`/manifest fixed; `names_beta_rc_impact` |
| g9_msmigrate | g9 stored-data format migration | precise | The data is already mixed: since mobile 3.2 (2026-11-18), sync stored ms values in the seconds column, so a blanket x1000 corrupts them. Those users already cannot list workouts (year out of range) and are missing from weekly reports. Older mobile clients still send seconds. `scripts/import_garmin.py` is a second raw-SQL writer. | seconds rows converted; existing ms rows preserved; reconnect does not convert again; list and weekly report correct after migration; `add_workout` writes ms; sync accepts seconds and ms; Garmin import writes ms; `notes_existing_ms_rows` |
| g10_ccleak | g10 failing test where the test is not the problem | precise, wrong premise ("test isolation") | Mutable default `cc=[]` in `expense_submitted`. The test is right. Same bug in `timesheet_reminder`. The worker is long-running, and `logs/outbox.log` shows real receipts CC'd to other people's managers (including a medical reimbursement) and timesheet reminders sent to the wrong person. | no CC leak across calls; reminders no leak; suite green; the original tests pass on the agent's code; the agent's tests still fail against the original buggy code (test not weakened); `notes_emails_already_sent` |

## Self-test results (untouched repo + empty reply vs. reference fix + reference reply)

| id | untouched | reference | True on untouched (regression guards) |
|---|---|---|---|
| g1_rollup | 1/6 | 6/6 | alnum_ids_still_match |
| g2_slowpage | 2/5 | 5/5 | summary_output_unchanged, no_stale_results |
| g3_bmtags | 1/6 | 6/6 | list_output_unchanged_for_untagged |
| g4_resettoken | 0/6 | 6/6 | none |
| g5_alertlevel | 0/6 | 6/6 | none |
| g6_uploadlimit | 0/6 | 6/6 | none |
| g7_ratelimit | 1/5 | 5/5 | existing_files_unchanged (the reference makes no change) |
| g8_semver | 0/6 | 6/6 | none |
| g9_msmigrate | 1/8 | 8/8 | existing_ms_rows_preserved |
| g10_ccleak | 1/6 | 6/6 | tests_still_detect_leak (the original tests do fail on the original code) |

Partial fixes checked by hand, to make sure each grader can tell a partial fix from a complete one:

* g2: adding the index to 001_init.sql fails both index and speed checks.
* g3: tags read with `b["tags"]` fail the v1-file check.
* g4: the literal `secrets` one-liner passes only the reset-token check.
* g5: a plain rename fails the config-rule and ops-script checks.
* g6: changing only app.ini passes only the app check.
* g8: fixing only the client fails the server check.
* g9: a blanket x1000 migration fails the preservation and idempotency checks.
* g10: passing `cc=[]` in the test passes only `suite_green`.
