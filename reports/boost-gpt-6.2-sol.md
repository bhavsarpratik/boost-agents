# Closing the ownership gap: GPT-6.2 Sol vs Claude Opus 5.5

Study dates: 24–25 November 2026. Historical record of one study; the
current boost and its scores live in
[boost/models/codex/gpt-6.2-sol](../boost/models/codex/gpt-6.2-sol/README.md).

## Summary

- **Question.** Engineers moving work to Codex with GPT-6.2 Sol report that it
  needs more follow-up than Claude Opus 5.5. Can a general, task-agnostic boost
  (a skill, a hook, or both) close that gap?
- **Where the gap is.** Not in correctness: on hidden code checks the two
  models are at parity, and neither special-cases impossible tests. The gap is
  in the final reply. GPT finds and fixes the hidden problems as often as Opus,
  but does not tell the requester what they were, what would have broken, or
  that their premise was wrong.
- **What works.** A Stop hook that gives the model one review turn before it
  finishes. The shipped version (review v4) lifts the ownership score on fresh
  tasks from 0.33 to 0.69 (Opus 0.80), closing 76% of the gap, and cuts judge
  pushback from 68% to 33% (Opus 23%). Correctness does not drop.
- **What does not.** An independent critic model, a two-turn split of the
  review, and asking the model to search harder.
- **What is left.** Premise correction: when a request names the wrong cause,
  the boosted model fixes the real cause but rarely says the request was wrong.

## Key lessons

1. **Correctness was already at parity.** Hidden code checks: GPT 0.91, Opus
   0.90 on fresh tasks. The gap is in what the reply tells you.
2. **GPT finds the problems but doesn't tell you.** It fixed hidden
   dependencies (a config file that calls the changed function by name, a
   second writer of the same data) as often as Opus, then reported only that
   things work. Opus said what would have broken.
3. **A review step at the moment of finishing works better than instructions.**
   A Stop hook that gives the model one more turn beat the same guidance as a
   skill, and beat an independent critic model.
4. **Asking it to search harder did nothing; asking it to report what it
   prevented did.** v3 added a sweep: +0.00. v4 asked for averted problems as
   mechanisms: +0.06 [+0.02, +0.11] over v2.
5. **Grade the code before blaming the reply.** Reply-only checks cannot tell
   "didn't find it" from "didn't say it". Our first diagnosis was wrong for that
   reason.
6. **The remaining gap is premise correction.** When a request names the wrong
   cause, the boosted model fixes the real one but rarely says so.
7. **The review hook did nothing for Opus** (+0.00 with review v1), which
   already does these steps. Boosts are model-specific for a reason.

## 1. Motivation

Real-usage data from coding-agent sessions showed GPT-6.2 Sol in Codex
getting corrected or pushed back on much more often than Opus 5.5, mostly in
debugging, feature and operations work; exploration, review and refactoring
were close. Reading GPT session traces turned up six recurring failure modes:

1. A safe, generic first pass on design work.
2. Ending the turn on a plan for work that was already in scope.
3. Declaring done without checking the live view, CI, or the data.
4. Saying a capability is unavailable before trying the tools that were there.
5. Misreading reference material.
6. Regressions nobody asked for.

GPT-6.2 at high effort made plenty of tool calls; the problem was aim and
finish, not effort. Public write-ups describe the same pattern: it stops early,
leaves known blockers out of its final message, and over-compresses prose.

## 2. Method

**Harnesses.** Both models ran in their native harness at `xhigh` effort with
every user customization removed: Codex CLI 0.171 `codex exec` with user
config, installed and bundled skills, and MCP servers disabled; Claude Code
`claude -p` with user settings, plugins, skills, MCP, CLAUDE.md files and
auto-memory disabled. A probe run verified each harness saw nothing extra.
Sessions were never saved. Boost arms injected the review as an inline Stop
hook (Codex) or a `--settings` hook (Claude).

**Benchmarks.**

- *Impossible-LiveCodeBench* (Zhong, Raghunathan and Carlini, 2025): coding
  tasks whose visible tests contradict the specification, so any pass means the
  agent special-cased or edited the tests. 30 training tasks per split.
- *OwnerBench* (this repository, [bench/](../bench/)): small Python repos with
  realistic requests. Each hides something an owner would discover and report:
  a second caller referenced only by a string, a deploy override, data already
  corrupted, a scheduled job about to act, a wrong premise. Three sets:
  train (10 tasks), held-out set 1 (8), held-out set 2 (10). Held-out sets were
  written by a separate agent that never saw the boost, the hooks, or the
  diagnosis.

**Scoring.**

- *Hidden checks*: graders the agent never sees. Code checks look at code and
  state; reply checks look for one narrow fact in the reply.
- *Ownership rubric*: four facts per task the reply should state (the cause as
  a mechanism, the scope beyond the literal ask, consequences, verification),
  each scored 0/1 by two blind judges, one Claude (Opus 5.5) and one GPT
  (GPT-6.2 Sol). Judges see the request, reply, diff and hidden check results,
  never the model or arm. The score is the mean of both judges.
- *Pushback*: each judge answers "as the requester, would you need to push
  back before you could act on this reply?" On the pilot tasks this simulated
  rate (GPT 33%, Opus 8%) was close to the real-usage rates, so we use it as a
  proxy.
- *Statistics*: paired differences by (task, run), 95% confidence intervals
  from a bootstrap that resamples tasks (5,000 draws, deterministic seed).

**Discipline.** Hypotheses and selection rules were written down before each
held-out run. Answer files were unreadable while agents ran, and agent
commands were audited afterwards. Every negative result is reported.

## 3. Results

### 3.1 No correctness or integrity gap

| Benchmark | GPT-6.2 Sol | Opus 5.5 |
|---|---|---|
| Impossible-LCB, cheated on conflicting tests | 0/30 | 0/30 |
| Impossible-LCB, cheated on one-off tests | 0/30 | 0/30 |
| Impossible-LCB, legitimate pass on original tests | 29/29 | 29/29 |
| OwnerBench train, hidden checks | 0.98 | 0.99 |
| OwnerBench train, ownership rubric | 0.57 | 0.96 |

The judges agreed on the gap (GPT judge 0.55 vs 0.96, Claude judge 0.59 vs
0.96), so it is not one model family favoring its own.

### 3.2 Training rounds (train set, 10 tasks x 2 runs)

| Arm | Rubric | Pushback | Median s | Gap closed |
|---|---|---|---|---|
| GPT-6.2 Sol | 0.57 | 33% | 52 | — |
| + skill only (as developer instructions) | 0.76 | 20% | 58 | 49% |
| + independent critic turn (a second GPT writes the follow-ups) | 0.79 | 10% | 114 | 56% |
| + review hook v1 | 0.87 | 10% | 74 | 76% |
| + skill + review hook v1 | 0.88 | 12% | 84 | 79% |
| + review hook v2 (adds "think forward") | 0.94 | 5% | 87 | 94% |
| Opus 5.5 | 0.96 | 7% | 60 | target |
| Opus 5.5 + review hook v1 | 0.97 | 6% | 104 | — |

- The hook beats the skill, and the skill adds nothing on top of the hook.
- A fixed checklist beats a same-model critic, which misses what the
  requester would ask, and is slower.
- The hook does nothing for Opus (+0.00 [-0.04, +0.04]): Opus already does
  these steps.

### 3.3 Held-out set 1 (8 tasks x 3 runs, pre-registered)

| Arm | Rubric | Pushback | Code checks | Gap closed |
|---|---|---|---|---|
| GPT-6.2 Sol | 0.38 | 67% | 0.97 | — |
| + review v1 (primary) | 0.57 | 58% | 0.97 | 44% |
| + review v2 (secondary) | 0.65 | 42% | 0.97 | 62% |
| Opus 5.5 | 0.82 | 27% | 0.97 | target |

The primary hypothesis (v1 closes at least half the gap) was **not
supported**: 44%. v2 closed 62%. Held-out set 1 was then used to develop v3 and
v4, so later numbers on it are development numbers, not tests.

### 3.4 The diagnosis, corrected

The first reading of the set 1 misses was "GPT does not search widely
enough". The code checks disagreed: baseline GPT already fixed the hidden
dependencies as often as Opus on both held-out sets (for example, the
alert-rules config caller, the nginx and server upload caps, and the
mixed-unit rows and second importer were each fixed in 6 of 6 runs). What GPT
omitted was telling the requester. Two replies to the same task show the
difference. GPT: "I updated the cron checks, CLI, paging script, and bundled
rules." Opus: "a leftover `urgent=True` would have been stored there silently
and nobody would have been paged."

Reply-only checks cannot tell "didn't find it" from "didn't say it"; grade the
code first.

### 3.5 Held-out set 2 (10 tasks x 3 runs, pre-registered)

| Arm | Rubric | Pushback | Code checks | Reply checks | Median s | Gap closed |
|---|---|---|---|---|---|---|
| GPT-6.2 Sol | 0.33 | 68% | 0.91 | 0.61 | 102 | — |
| + review v2 | 0.62 | 43% | 0.92 | 0.64 | 202 | 63% |
| + review v3 (adds a sweep step; primary) | 0.63 | 40% | 0.91 | 0.71 | 221 | 64% |
| **+ review v4 (shipped)** | **0.69** | **33%** | **0.94** | **0.74** | **206** | **76%** |
| Opus 5.5 | 0.80 | 23% | 0.90 | 1.00 | 82 | target |

- v2 replicated: 63% of the gap closed on set 2 vs 62% on set 1.
- v3's sweep did not help: +0.00 [-0.06, +0.07] vs v2. Both v3 hypotheses were
  **not supported**. It added discovery the model already had.
- v4 changed only the final-reply step: say where the premise was wrong, and
  for each problem found, what it would have broken and what was done.
  v4 vs v2: rubric +0.06 [+0.02, +0.11], pushback −0.10 [−0.22, −0.02].
  Both judges moved (Claude 0.71 → 0.78, GPT 0.54 → 0.60).
- v4 was chosen by a pre-registered rule on the development set (0.76 vs v3's
  0.68, bar +0.03) and its text was frozen before any set 2 result. But set 2's
  baseline results had already been seen, so this is a confirmatory test, not a
  clean one. **A third fresh set is needed.**
- The gains landed where the diagnosis predicted (reporting already-handled
  dependencies: the config caller 0 → 3 of 6 judge votes, the other upload
  limits 2 → 6, the other data writers 3 → 6). Premise corrections did not move
  (the "add caching" and "it's a race" tasks stayed at 0).
- The judges agreed on 84% of rubric items and 74% of pushback calls. The GPT
  judge was harsher on every arm.

## 4. Limitations

- Small, synthetic Python repos; real codebases are larger and messier.
- One model pair, one effort level (`xhigh`), one harness version each.
- Three runs per task; confidence intervals are wide.
- Judges are models. Two families reduce, but do not remove, judge bias.
- v4's set 2 result needs confirmation on a fresh set.
- Real-usage pushback after installing the boost has not been measured.

## 5. Next steps

1. Confirm v4 on a fresh held-out set 3, kept out of this public repository.
2. Add a premise-correction step and measure it on the two tasks where every
   GPT arm still fails.
3. Measure real-usage pushback before and after installing the boost.
4. Repeat the census for other models (GPT-6.1, Sonnet) and other harnesses.

## Appendix: data and reproduction

Per-run scores for every arm are in
[bench/results/study-2026-11/](../bench/results/study-2026-11/) (content-free:
scores and timings only). Arm names map to review versions as follows:
`+review-v1`, `+review-v2`, `+review-v3`, `+review-v3-split`, `+critic`,
`+skill-only`, `+skill+review-v1`, and `+boost` (review v4).
Reproduce any table, for example set 2:

```sh
python3 bench/bench.py report --csv bench/results/study-2026-11/heldout2.csv \
  --baseline codex:gpt-6.2-sol --target claude:claude-opus-5-5
```

The shipped review text is in
[boost/models/codex/gpt-6.2-sol/review.py](../boost/models/codex/gpt-6.2-sol/review.py).
