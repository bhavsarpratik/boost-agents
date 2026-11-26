# boost-agents

Model-specific boosts for coding agents. Install one plugin once; it applies a
tested review step to each model it supports, only when that model is
running, and leaves every other model alone. Each boost ships with the
benchmark that measured it.

## Boosted models

| Harness | Model ID | What it fixes | Measured effect |
|---|---|---|---|
| Codex CLI | [`gpt-6.2-sol`](boost/models/codex/gpt-6.2-sol/README.md) | Correct work, but replies leave out what the requester needs: what else the change touched, what it prevented, where the request's premise was wrong | Ownership score 0.33 → 0.69 (Opus 5.5: 0.80); judge pushback 68% → 33% |

New models arrive as plugin updates; you don't install anything per model.

## Install

```sh
codex plugin marketplace add bhavsarpratik/boost-agents
codex plugin add boost@boost-agents
```

Then start `codex`, type `/hooks`, and approve the `boost` Stop hook. Codex
runs a plugin hook only after you approve it.

The install is user-wide: it works in every project and every new session.
Restart sessions that were already open. Mention `$boost` in a prompt to force
the skill in; the review runs on its own.

| Task | Command |
|---|---|
| Check the setup | `python3 scripts/doctor.py` (from a clone) |
| Update | `codex plugin marketplace upgrade boost-agents`, then `codex plugin add boost@boost-agents`, then approve the hook again in `/hooks` |
| Skip every review for one session | `BOOST_REVIEW=0 codex` |
| Skip one model's review | `BOOST_DISABLE_MODELS=gpt-6.2-sol codex` |
| Use a custom deployment name | `BOOST_MODEL_ALIASES="my-gpt62=gpt-6.2-sol" codex` |
| Remove | `codex plugin remove boost@boost-agents` |

Requires Codex CLI 0.171 or later (tested with 0.171; 0.147 cannot run
GPT-6.2 Sol) and `python3` 3.9 or later. Tested on macOS.

Codex approves plugin hooks against the plugin's exact contents, so every
update, including one that only adds another model, asks you to approve the
hook again. Until you do, the skill still works and the review is off.

### Upgrading from owner-mode

If you installed the earlier `owner-mode` zip, remove it first so GPT-6.2
turns don't get two reviews:

```sh
sh ~/.agents/skills/owner-mode/uninstall.sh
```

It saves your lessons file; move it to `~/.agents/boost/lessons.md` to keep it.

## How it works

```
boost/                              the plugin
├── .codex-plugin/plugin.json
├── hooks/hooks.json                one Stop hook for all models
├── hooks/dispatch.py               reads the running model, applies its review, or does nothing
├── models/codex/gpt-6.2-sol/       review.py, README, CHANGELOG (scores)
├── models/claude/                  reserved for Claude Code models
└── skills/boost/SKILL.md           shared guidance, $boost
```

- **The hook knows the model.** Codex passes the running model's ID to every
  hook. The dispatcher applies a review only if
  `models/<harness>/<model-id>/review.py` exists; any other model, plain
  questions, and errors let the turn finish untouched.
- **Each model is versioned on its own.** A model's folder holds its review,
  its scores and its changelog, and a test pins the review text so it cannot
  change without new measurements.
- **Measured before shipped.** Every review version records its scores on
  tasks it was not tuned on.

## What we learned (GPT-6.2 Sol vs Claude Opus 5.5)

From about 700 benchmark runs, blind-judged by a Claude and a GPT model.
Full write-up: [reports/boost-gpt-6.2-sol.md](reports/boost-gpt-6.2-sol.md).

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

## Benchmark

[bench/](bench/README.md) holds the task sets, the runner, the blind judge and
the statistics, plus the per-run scores from the study, so every number above
can be re-derived:

```sh
python3 bench/bench.py report --csv bench/results/study-2026-11/heldout2.csv \
  --baseline codex:gpt-6.2-sol --target claude:claude-opus-5-5
```

To measure the boost yourself, or a new model, see
[bench/README.md](bench/README.md). To add a model, see
[docs/adding-a-boost.md](docs/adding-a-boost.md).

## Repository layout

| Path | What |
|---|---|
| `.agents/plugins/marketplace.json` | Codex marketplace index |
| `boost/` | The plugin: skill, dispatcher hook, one folder per boosted model |
| `bench/` | OwnerBench task sets, runner, judge, statistics, published scores |
| `reports/` | Study write-ups |
| `docs/` | Methodology and how to add a model |
| `scripts/doctor.py` | Checks Codex version, plugin install, hook approval, default model |
| `tests/` | Plugin, hook and benchmark tests: `python3 -m unittest discover -s tests` |
