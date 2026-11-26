# GPT-6.2 Sol in Codex

The boost for **GPT-6.2 Sol** (`gpt-6.2-sol`). It makes the model finish work
the way a careful owner would: sweep the project for whatever else the change
touches, check the result where the user will look, and tell the user what was
wrong and what it prevented, not only that "it works".

| | |
|---|---|
| Harness | Codex CLI 0.171 or later (tested with 0.171) |
| Model ID | `gpt-6.2-sol` |
| Tested at | `model_reasoning_effort = "xhigh"` |
| Review | v4 ([review.py](review.py)) |

It ships inside the `boost` plugin; installing the plugin enables it. See the
[repository README](../../../../README.md#install).

## What you will see

On turns where GPT-6.2 Sol used tools, Codex shows "boost: reviewing before
finishing", the model takes one more pass, and the final reply is fuller. Plain
questions are not reviewed.

| You want to | Do this |
|---|---|
| Skip this model's review | `BOOST_DISABLE_MODELS=gpt-6.2-sol codex` |
| Use a custom deployment name for this model | `BOOST_MODEL_ALIASES="my-gpt62=gpt-6.2-sol" codex` |

## The review

The first time the model tries to end a turn that used tools, it is asked to:

1. Sweep the project for other callers, overrides, existing evidence and
   scheduled jobs that touch what it changed.
2. List each requirement with the evidence that it is met.
3. Run the real entry point, not only unit tests.
4. Compare what it observed with the request's assumptions.
5. Think forward to who or what was already affected.
6. Write the reply: answer first, where the premise was wrong, the cause as a
   mechanism, each problem the sweep found with what it would have broken.

## Measured effect

Held-out set 2 (10 fresh tasks x 3 runs), blind judges from two model
families. Full method and caveats: [the report](../../../../reports/boost-gpt-6.2-sol.md).

| Arm | Ownership score | Judge would push back | Code checks | Median time |
|---|---|---|---|---|
| GPT-6.2 Sol, no boost | 0.33 | 68% | 0.91 | 102 s |
| GPT-6.2 Sol + boost (review v4) | 0.69 | 33% | 0.94 | 206 s |
| Claude Opus 5.5, no boost | 0.80 | 23% | 0.90 | 82 s |

- It closes 76% of the gap to Opus on the ownership score.
- It does not lower correctness: code checks +0.03 [+0.00, +0.07].
- Turns that use tools take about twice as long.
- These numbers measure the review alone. The skill was measured separately
  in the pilot: alone it closed about half the gap, and adding it to the review
  added nothing measurable.
- Not yet measured: other reasoning efforts, tasks other than small Python
  repos, and a third fresh task set.

## Known limits

- In Codex sessions that are not saved (`codex exec --ephemeral`), the hook
  cannot see whether the turn used tools, so it also reviews plain questions.
- Premise correction is the main remaining gap to Opus: when a request names
  the wrong cause ("it's a race", "add caching"), the boosted model fixes the
  real cause but rarely says the premise was wrong.

## Changelog

See [CHANGELOG.md](CHANGELOG.md).
