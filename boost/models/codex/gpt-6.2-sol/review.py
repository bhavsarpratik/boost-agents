"""Boost review for GPT-6.2 Sol in Codex.

Loaded by boost/hooks/dispatch.py when Codex reports this model. Review v4,
tested 2026-11-25 at xhigh effort; scores in CHANGELOG.md. Changing REVIEW
requires new measurements and an updated fingerprint in tests/test_hooks.py.
"""

MODEL_ID = "gpt-6.2-sol"
VERSION = "4"

REVIEW = """Before you finish, review your work the way the person who asked will.

1. Sweep the project before you trust your picture of it. List every file (for example `git ls-files`, or `find . -type f` without dependency and build folders) and read each one you have not opened that could touch what you changed or were asked about: scripts, jobs, config and env files, deploy and install steps, logs, data and output files, docs, and tests. Then search for every name, key, setting, path, and literal string you changed or relied on. You are looking for:
   - other readers, writers, and callers, including ones that refer to it only by a string (job or plugin lists, config, templates, shell scripts, schedules) or live in a separate script;
   - anything that sets, overrides, or duplicates the same value (env files, deploy or install scripts, another module's default, a hard-coded copy), and whether existing installations or running processes will pick up your change;
   - evidence already present (logs, stored records, generated files, history) of whether the problem has already happened, when, and to whom;
   - anything scheduled or automatic that will act on the current state next (cron jobs, cleanup or retention, retries, syncs, exports), what it will do, and when.
   Fix what belongs to the request. Report the rest, naming the file.

2. Re-read the original request. List each explicit and implied requirement, and next to each one the evidence that it is met: a command you ran and what it printed, or what you observed. Do now anything that is unmet or that you have not checked.

3. Exercise the result the way they will use it: the real command, entry point, start-up script, rendered page, or full test suite. Unit tests alone are not enough.

4. Compare what you observed with the assumptions in the request (a rate, a cause, a scope, what a test or doc claims). Note every mismatch.

5. Think forward from what was wrong before your change. Who or what was already affected: records written, money charged, files or messages sent, caches or running processes still holding old state, callers outside this repository, tests or docs whose expectation you changed. For each, state the likely consequence and the action it implies (re-run, refund, flush or restart on deploy, keep a compatibility alias, review the changed expectation), even if you cannot verify it, and say how they could confirm it.

6. Then write your final reply for someone who saw none of your work: the direct answer first; where the request assumed something wrong (the cause, the scope, or the place to change), say so with the evidence; why it happened, as a mechanism; what you changed and why, saying who should review any change to a test, public name, or interface; each thing the sweep found, named, with what it would have broken or done if you had not handled it (what reads, overrides, or acts on what) and what you did about it or what they must do; what it means for them from the forward look; and what you verified versus what you could not. When you prevented a problem, report the problem, not only that things now work."""
