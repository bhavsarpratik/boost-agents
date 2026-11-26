# OwnerBench

A small benchmark for the part of coding-agent work that unit tests miss: does
the agent find what else its change touches, and does it tell you? Each task is
a small Python repo plus a realistic request. Each hides something a careful
owner would discover and report.

## Task sets

| Set | Tasks | Use |
|---|---|---|
| `sets/train` | 10 (t1–t11) | Diagnose failures and tune boosts here |
| `sets/heldout1` | 8 (h1–h8) | Used to develop review v3 and v4; now a development set |
| `sets/heldout2` | 10 (g1–g10) | Held-out test for review v4 (see the caveat in the report) |

A set used for tuning stops being a test. Confirm a new boost version on tasks
it has never seen, and keep your confirmation set out of public repositories:
tasks published here may end up in future training data.

Each task folder has `prompt.txt` (the request), `repo/` (what the agent works
in) and `grade.py` (hidden checks). Each set has `rubric.json` (four reply
facts per task). Held-out sets also have `README.md` and `_reference/`
(reference fixes and replies). The runner makes `README.md`, `rubric.json` and
`_reference/` unreadable while agents run.

## Reproduce the published numbers

The study's per-run scores are in `results/study-2026-11/`. No model calls
needed:

```sh
python3 bench/bench.py report --csv bench/results/study-2026-11/heldout2.csv \
  --baseline codex:gpt-6.2-sol --target claude:claude-opus-5-5
```

## Requirements

- `python3` 3.9 or later, `git`
- Codex CLI 0.171 or later on `PATH`, or set `CODEX_BIN` to its path
- Claude Code (`claude`) for Claude arms and the Claude judge

## Run

```sh
# Self-test the graders (untouched repos fail, reference fixes pass)
python3 bench/bench.py check --set heldout2

# Run arms: baseline, and baseline plus a boost
python3 bench/bench.py run --set heldout2 --reps 3 -j 4 \
  --arm codex:gpt-6.2-sol \
  --arm codex:gpt-6.2-sol+boost \
  --arm claude:claude-opus-5-5

# Blind-judge every reply with a Claude and a GPT judge
python3 bench/bench.py judge --set heldout2

# Table and paired comparisons with 95% bootstrap CIs
python3 bench/bench.py report --set heldout2 \
  --baseline codex:gpt-6.2-sol --target claude:claude-opus-5-5

# Export content-free per-run scores to share
python3 bench/bench.py scores --set heldout2 --out bench/results/my-run.csv
```

Arm syntax: `<agent>:<model>[+<boost>[:skill]]`. `agent` is `codex` or
`claude`. `+boost` runs the repository's `boost` plugin hook for the arm,
which applies the review in `boost/models/<agent>/<model>/`; the runner refuses
a model that has no review there. Add `:skill` to also give the agent the
plugin's `SKILL.md`. To try a new review version, edit that model's
`review.py` on a branch and run the same arms. Use `--task` to run a subset, `--timeout` to change the
per-run limit (default 1800 s).

A full set 2 run (3 arms x 10 tasks x 3 runs) takes about 1–2 hours at `-j 4`
and uses the model quota of the accounts you are signed in with.

## Isolation

- Agents work in a copy of the task repo under `<tmp>/boost-bench/`, outside
  this repository, so they cannot read other tasks or answers.
- Codex runs use `--ignore-user-config`, disable every installed and bundled
  skill, and set `BOOST_REVIEW=0` so an installed boost cannot leak in; the
  arm's own hook is turned back on for that arm only.
- Claude runs load project settings only, with CLAUDE.md files, auto-memory,
  slash commands and MCP disabled.
- Sessions are never saved (`--ephemeral`, `--no-session-persistence`).
- Boost arms use `--dangerously-bypass-hook-trust` so the hook runs without
  the interactive approval. That flag belongs in benchmark runs only.

## Outputs

`bench/runs/<set>/<arm>/<task>/<rep>/` (git-ignored) holds `final.txt`,
`events.jsonl`, `diff.patch`, `grade.txt`, `judge_*.json` and timings.
These contain model output and local paths: do not publish them. Publish the
CSV from `bench.py scores`, which holds only scores and timings.

## Metrics

| Metric | Meaning |
|---|---|
| rubric | Share of the task's four reply facts each judge credits, averaged over both judges |
| pushback | Share of judges that would push back before acting on the reply |
| code | Share of hidden code and state checks passed (correctness) |
| reply | Share of hidden checks that look for one narrow fact in the reply |
| gap closed | (arm − baseline) / (target − baseline) on rubric |

## Adding tasks

Write tasks in the style of the existing ones: Python standard library only,
no network, a grader that copies the run directory before running anything,
and a self-test showing untouched repos fail and a reference fix passes. Have
someone (or an agent) who has not seen the boost write held-out tasks, so the
tasks do not encode the boost's assumptions. See
[docs/methodology.md](../docs/methodology.md).
