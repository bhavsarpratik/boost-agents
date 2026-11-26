# Changelog: GPT-6.2 Sol review

Every version that changes the review text must be re-measured on a task set
it was not tuned on, and its fingerprint updated in
`tests/test_hooks.py`. Scores: ownership rubric (mean of a Claude and a GPT
judge) and judge pushback rate, GPT-6.2 Sol at xhigh effort.

## review v4 (2026-11-25), boost plugin 1.0.0

First release in boost-agents (earlier versions shipped as "owner-mode").

- Keeps the v3 sweep; the final-reply step now asks the model to say where the
  request's premise was wrong, and for each problem the sweep found, what it
  would have broken (what reads, overrides, or acts on what) and what was done.
- Acts only when Codex reports `gpt-6.2-sol` as the running model.
- Held-out set 2: rubric 0.69 (v2 0.62), pushback 33% (v2 43%), 76% of the gap
  to Opus closed. v4 vs v2: +0.06 [+0.02, +0.11].
- Caveat: set 2's baseline results were inspected before this test was chosen
  (the v4 text was frozen first). A clean confirmation needs held-out set 3.
- Review text fingerprint (sha256):
  `b2c26215ea8129176bdba1586fc13cebb73a6484903ca001fc6a09c900b4a584`

## review v3 (2026-11-25, not released)

Added a sweep step before the review: list every file, read the unread ones
that could touch the change, search for every name and string it relied on.
Set 2: rubric 0.63, no better than v2 (+0.00 [-0.06, +0.07]). Diagnosis: GPT
already found and fixed the hidden dependencies; it did not report them.

## review v2 (2026-11-25, shipped as owner-mode)

Added "think forward": who or what was already affected, and the action it
implies. Held-out set 1: 62% of the gap closed; set 2: 63%.

## review v1 (2026-11-25, research only)

Re-read the request, list requirements with evidence, exercise the real entry
point, write the reply for someone who saw none of the work. Held-out set 1:
44% of the gap closed.
