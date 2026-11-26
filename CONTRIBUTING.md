# Contributing

Boosts here are measured before they ship. A change to a model's review needs
new scores on tasks it was not tuned on.

## Repository layout

| Path | What |
|---|---|
| `.agents/plugins/marketplace.json` | Codex marketplace index |
| `boost/` | The plugin: skill, dispatcher hook, one folder per boosted model ([details](boost/README.md)) |
| `bench/` | OwnerBench task sets, runner, judge, statistics, published scores ([details](bench/README.md)) |
| `reports/` | Study write-ups |
| `docs/` | [Methodology](docs/methodology.md) and [how to add a model](docs/adding-a-boost.md) |
| `scripts/doctor.py` | Checks Codex version, plugin install, hook approval, default model |
| `tests/` | Plugin, hook and benchmark tests |

## Checks

```sh
python3 -m unittest discover -s tests            # fast suite
BOOST_SLOW_TESTS=1 python3 -m unittest tests.test_bench.GraderTests   # grader self-test
python3 bench/bench.py check                     # every task set's graders
```

The tests fail if a review's text changes without an updated fingerprint, if
a model folder is missing its README or CHANGELOG, if a Markdown link breaks,
or if a file contains a local home path.

## Common changes

- **Add a model:** [docs/adding-a-boost.md](docs/adding-a-boost.md).
- **Improve a review:** edit `boost/models/<harness>/<model-id>/review.py` on a
  branch, measure it against the current version with
  [bench/](bench/README.md), and record the scores in that model's
  `CHANGELOG.md` and the fingerprint in `tests/test_hooks.py`.
- **Add tasks:** see [bench/README.md](bench/README.md#adding-tasks). Keep
  your confirmation set private; public tasks can leak into model training.

## Publishing results

Share per-run scores from `bench.py scores` (scores and timings only). Never
commit `bench/runs/`: it holds model output and local paths.
