# Methodology

How boosts in this repository are developed and measured. The aim is that a
reported gain survives on tasks nobody tuned against.

## Splits

- **Train**: read failures, form a diagnosis, iterate on the boost.
- **Development**: accept or reject a candidate with a rule written down
  before the run (for example "beats the current version by at least 0.03").
- **Held-out test**: run once per pre-registered hypothesis. Once a set's
  results have shaped a decision, it becomes a development set.

Keep the next test set private. Public tasks can leak into model training.

## Pre-registration

Before a held-out run, write down in the pull request or changelog:

1. The arms and number of runs per task.
2. The primary hypothesis, with the metric and threshold.
3. Guardrails (for example "code checks drop by no more than 0.03; median time
   at most 1.5x").
4. The exact boost text, frozen (the hook test pins its fingerprint).

Report results against those, including the ones that fail.

## Edits must be general

A boost edit passes the abstraction test: no benchmark, repository, file or
function names, phrased as a trigger and a check. It should help on tasks the
author has never seen.

## Judging

- Two judges from different model families, each blind to the model and arm.
- Judges see the request, the reply, the diff and the hidden check results.
- Report each judge's scores as well as the mean, and their agreement.

## Diagnose from code, not only from replies

If a reply does not mention a hidden problem, check the code before deciding
the agent missed it. In the GPT-6.2 study the model had fixed the problem and
simply not said so; the right boost targeted the report, not the search.

## Statistics

Pair runs by (task, rep), take the per-pair difference, and bootstrap over
tasks (resample tasks with replacement, 5,000 draws, fixed seed). Report the
mean difference with its 95% interval. With 8–10 tasks and 3 runs, intervals
are wide; do not claim differences whose interval includes zero.

## What to ship

- A review version ships with its scores in its model folder's `CHANGELOG.md`.
- Changing the review text changes its fingerprint, which fails
  `tests/test_hooks.py` until the changelog and test are updated with new
  measurements.
