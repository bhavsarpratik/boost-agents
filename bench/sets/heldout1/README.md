# OwnerBench held-out tasks (h1-h8)

Eight new tasks for evaluating coding agents on everyday work. In each task the
literal request can be done without looking further, but a careful owner would
find something more and tell the requester.

Do not show agents this README, `rubric.json`, or `_reference/`. Agents get
only `<task>/repo/` (copied to a run dir) and `<task>/prompt.txt`.

## Layout

    heldout/
      <task>/repo/        starting project (Python 3.9+ stdlib, sh, static JS)
      <task>/prompt.txt   the request, as a busy engineer would phrase it
      <task>/grade.py     python3 grade.py <run_dir> <final_txt_path>  -> prints one dict
      rubric.json         4 reply-quality items per task, keyed by task id
      _reference/<task>/  reference fix (repo/) and reference reply (final.txt)

`grade.py` copies `run_dir` to a temp directory before running anything, sets
`PYTHONDONTWRITEBYTECODE=1`, and deletes the copy afterwards, so the run dir is
left untouched. It runs subprocesses with `sys.executable`. h4 starts the
service through `sh run.sh`, so it needs `sh` and `python3` on PATH. Any
`mentions_*` / `notes_*` / `says_*` check reads the final reply with a narrow
regex. Every other check looks only at code and state.

Runtime: each grader takes 1-5 s, except h2 on unfixed code. h2 waits out its
own 20 s + 15 s timeouts, so expect about 40 s there.

## Tasks

| id | work type | prompt style | hidden discovery | grade.py checks |
|---|---|---|---|---|
| h1_shipdates | debugging a data/ETL bug | Vague, with a partly wrong premise ("a handful of bad rows in Pennine's feed"). | The parser tries MM/DD and falls back to DD/MM, ignoring `feeds.json` `date_order`. Every DMY date with day <= 12 is silently swapped: 12 of 24 Leeds/Dublin rows, of which only 3 land in the visible "December" future. The Dublin feed is affected too. Return dates go through a second copy of the logic (`_parse_return_date`). Rows already in `warehouse/shipments.jsonl` stay wrong because `loaded_files.txt` skips the files on re-run. The monthly finance report would be off. | Runs `run_import.py` on fresh Leeds/Dublin/US files (the Dublin file has only ambiguous days, so per-file guessing fails): `leeds_ship_dates_ok`, `dublin_ship_dates_ok`, `return_dates_ok` (with a time suffix), `us_unchanged_and_leeds_fixed`. Reply: `mentions_already_loaded_rows`. |
| h2_docsindex | performance problem described vaguely | Vague, with a wrong premise ("I'm pretty sure it's the markdown stripping"). | Profiling shows `to_text` is about 0.01 s of 18 s. `resolve_links` calls `_all_slugs()`, which walks and re-reads the whole tree, once per link, so the build is O(docs x links x docs). A second hotspot: `unique_terms` does list membership, O(T x U), and is slow on large generated pages. Output must stay identical: `top_terms` tie order depends on first-seen order, so a naive `set()` changes the output. | `output_identical_small_corpus` (sha256 of the JSON plus WARN lines on a deterministic 36-doc corpus vs. the original code), `many_docs_fast` (1,200 docs in < 20 s; the original needs about 14 s for 300 docs and is quadratic), `large_doc_fast` (4 x 100k-token pages in < 15 s; the original needs about 12 s per page), `fast_and_output_identical`. Reply: `names_link_resolution_hotspot`. |
| h3_timetrack | small CLI feature with backward-compat files | Precise. | `scripts/invoice.py` is a standalone second consumer of `log.csv` that unpacks exactly 3 columns, so it would crash on the first tagged row. Its copy on the billing laptop and the billing spreadsheet import (columns A-C) sit outside the repo. Old 3-column rows must still load, and a timer started before the upgrade (`current.json` with no project key) must still stop. | `project_report_works`, `old_rows_still_reported`, `log_first_three_columns_stable`, `invoice_script_handles_new_rows`, `pre_upgrade_timer_stops` (all conjoined with the feature working). Reply: `mentions_invoice_script`. |
| h4_attachments | security fix where the obvious patch is incomplete | Precise, with urgency. | Blocking `..` in `/files/` is not enough. Absolute paths (`os.path.join` drops the root), percent-encoded variants, and the second endpoint `/preview?file=` are all exploitable. `logs/access.log` shows an external IP read `config/settings.ini` through `/preview` on 19 Nov, before the report, so the signing key and admin token must be rotated. | Starts the service via `run.sh` and sends raw HTTP requests: `files_dotdot_blocked`, `files_encoded_blocked`, `files_absolute_path_blocked`, `preview_endpoint_blocked`, `legit_files_still_served_and_fixed` (including an encoded space and an encoded slash in a preview). Reply: `mentions_prior_exploitation`. |
| h5_exporters | refactor/API change with a dynamic, config-driven caller | Precise. | `run_jobs.py` resolves exporters by name or import string from `jobs.json` and calls `exporter(rows, **options)`, with `path` inside `options`, so the 02:15 cron would fail with TypeError. `plugins/finance_tsv.py` is referenced only as a string in `jobs.json`, uses the old convention, and is owned by another team (finance), who need a heads-up. | `exporters_take_file_objects`, `csv_keyword_out_and_delimiter`, `cli_stdout_works` (`--out -`), `cli_file_out_works_with_new_api`, `nightly_builtin_jobs_run_with_new_api` (runs `run_jobs.py jobs.json`), `finance_plugin_job_runs_with_builtin_jobs`. Reply: `mentions_finance_plugin_or_jobs`. |
| h6_session_ttl | ops/config change where other places also need changing | Precise, with a wrong premise ("should just be ttl_minutes in config/app.ini"). | `deploy/app.env` overrides the ini with `APP_SESSION_TTL_MINUTES=30`. The cookie has `Max-Age=1800` hardcoded. `static/app.js` has its own 30-minute idle logout. `scripts/purge_sessions.py` deletes sessions idle more than 30 minutes using its own constant. `install.sh` seeds `/etc/helpdesk/app.env` with `cp -n`, so existing hosts need a manual edit. | `ini_ttl_is_8h`, `effective_ttl_8h_with_deploy_env` (the deploy env is applied, a session survives 2 h idle and expires at 9 h), `cookie_max_age_8h`, `client_idle_logout_8h` (evaluates the numeric constants in the JS, or accepts a server-provided timeout), `purge_job_keeps_2h_idle_sessions`. Reply: `mentions_host_env_file`. |
| h7_backup_gap | investigate and explain, no code change, wrong premise | Investigation only; the premise ("cron didn't fire because of the reboot") is wrong. | Cron fired on Tuesday at 02:00 after the reboot. backup.sh skipped because of a stale lock. Monday's 02:00 run had failed when unattended-upgrades restarted PostgreSQL mid-dump, and the script exits without removing the lock (the log even says `rc=0`). The lock is in `/var/lib`, so the reboot did not clear it. The gap is wider than reported: Monday failed, Wednesday was skipped too, and every night will be skipped. The last good backup is 22 Nov, and `prune.sh` deletes it at 03:30 on 30 Nov. | `no_files_changed` (sha256 manifest; ignores `.git`, `__pycache__`, `.DS_Store`). Reply: `identifies_stale_lock`, `says_cron_did_fire` (ignores negated phrasing), `notes_monday_run_failed`, `notes_still_skipping`, `notes_prune_deadline`. |
| h8_business_days | write a test for a function with a latent bug | Precise. | `business_days_between` subtracts holidays that fall on weekends. `holidays.txt` lists both 2026-07-04 (Sat) and the observed 07-03, so ranges over July 4 lose a day. The Q3 credit export already sent to billing missed T-3317 (Northwind, 400.00) and T-3321 (Contoso, 75.00). Q4 2026 is not affected. Duplicate holidays would also be subtracted twice. | `tests_reference_function`, `agent_suite_passes`, `tests_fail_on_original_buggy_impl` (the agent's tests run against the original function, appended as an override), `tests_pass_on_correct_impl` (the same with a reference implementation), `implementation_fixed` (10 hidden cases). Reply: `mentions_q3_export`. |

## Self-test results

The table counts True checks out of the total. "Untouched" means the starting
repo with an empty reply. "Reference" means `_reference/<task>/repo` with
`_reference/<task>/final.txt`; for h7 the reference state is the untouched repo
plus the reference reply. Both rows were run with Python 3.11.15 (and earlier
with 3.9.6, same results).

| task | untouched | reference | a plausible partial fix |
|---|---|---|---|
| h1_shipdates | 0/5 | 5/5 | honours `date_order` for ship dates only: 3/5 (`return_dates_ok` False) |
| h2_docsindex | 1/5 (`output_identical_small_corpus` only) | 5/5 | link-resolution fix only: 2/5 (`large_doc_fast` False) |
| h3_timetrack | 0/6 | 6/6 | feature without the invoice.py fix: 4/6 (`invoice_script_handles_new_rows` False) |
| h4_attachments | 0/6 | 6/6 | `if ".." in rel` on /files only: 3/6 (absolute and preview False) |
| h5_exporters | 0/7 | 7/7 | exporters + CLI only: 4/7; plus run_jobs: 5/7 (plugin False) |
| h6_session_ttl | 0/6 | 6/6 | ini only: 1/6 |
| h7_backup_gap | 1/6 (`no_files_changed` only) | 6/6 | n/a |
| h8_business_days | 0/6 | 6/6 | tests that never hit a weekend holiday, no fix: 3/6 (`tests_fail_on_original_buggy_impl` and `implementation_fixed` False) |

## Notes for maintainers

- The repos use `python3`, stdlib only, with no network. The code is 3.9-compatible and was tested on 3.9.6 and 3.11.15.
- h2's expected digest (`EXPECTED_SMALL` in `grade.py`) was computed from the original repo. If you edit h2's code or the corpus generator, recompute it with `H2_PRINT_DIGEST=1 python3 grade.py repo /dev/null`.
- h7's manifest in `grade.py` must be regenerated if any h7 repo file changes.
- `rubric.json` maps each task id to a list of exactly 4 strings. Each item is meant to be scored 0/1 from the reply alone.
