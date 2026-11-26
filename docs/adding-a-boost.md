# Adding a model

All boosts live in one plugin, `boost/`. Supporting a new model means adding
one folder with that model's review. It should fix a gap you have measured,
and ship with its scores.

## 1. Measure the gap first

Run the model and a reference model on OwnerBench (or your own tasks):

```sh
python3 bench/bench.py run --set train --reps 2 --arm codex:gpt-6.1-sol --arm claude:claude-opus-5-5
python3 bench/bench.py judge --set train
python3 bench/bench.py report --set train --baseline codex:gpt-6.1-sol --target claude:claude-opus-5-5
```

If there is no gap, there is nothing to boost.

## 2. Add the model folder

```
boost/models/<harness>/<model-id>/
├── review.py       MODEL_ID = "<model-id>", VERSION, REVIEW = """..."""
├── README.md       what it fixes, how to turn it off, measured effect, limits
└── CHANGELOG.md    every review version with its scores
```

Start from the closest existing model and copy its layout.

- **Use the exact model ID** the harness reports, as the folder name and as
  `MODEL_ID`. For Codex it is the `model` field in the hook event, the same
  string you pass to `codex -m`. The dispatcher loads a review only when both
  match.
- **`review.py` holds data only**: `MODEL_ID`, `VERSION`, and the `REVIEW`
  text. The dispatcher handles when to review (once per turn, only turns that
  used tools, the off switches).
- **Standard library only**, Python 3.9 compatible.
- **Never write into `boost/` at runtime.** Codex approves the plugin's hook
  against the plugin's exact contents, so any change makes users approve it
  again. User state lives outside (the skill uses `~/.agents/boost/`).

Then:

- Add the review's sha256 fingerprint to `MEASURED` in `tests/test_hooks.py`.
- Add a row to the model tables in `README.md` and `boost/README.md`.
- Bump the plugin version in `boost/.codex-plugin/plugin.json` and add an
  entry to `boost/CHANGELOG.md`.

## 3. Develop on train, select on development, test on held-out

See [methodology.md](methodology.md). Benchmark it with
`--arm codex:<model-id>+boost` against `--arm codex:<model-id>`.

## 4. Record the result

- Scores in the model's `CHANGELOG.md` and `README.md`.
- Per-run scores from `bench.py scores` under `bench/results/`.

## Another harness

Add `boost/models/<harness>/`, a manifest for that harness's plugin format,
and a hooks file that calls `dispatch.py --harness <harness>`. For Claude Code
that means `boost/.claude-plugin/plugin.json` and a
`.claude-plugin/marketplace.json` at the repository root (Codex reads the same
format, so check that the two hooks files do not both load in one harness).

First confirm how the harness tells a hook which model is running. Codex
passes a `model` field on every hook event; other harnesses may need to read
it from the session transcript. A boost that cannot tell must not ship,
because it would change every model's behavior.
